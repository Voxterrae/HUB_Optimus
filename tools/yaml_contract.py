# PyYAML-derived merge traversal; upstream MIT notice:
# Copyright (c) 2017-2021 Ingy döt Net
# Copyright (c) 2006-2016 Kirill Simonov
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of
# this software and associated documentation files (the "Software"), to deal in
# the Software without restriction, including without limitation the rights to
# use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
# of the Software, and to permit persons to whom the Software is furnished to do
# so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Explicit HUB YAML loaders with bounded, ordered merge-key expansion.

This module leaves PyYAML and its installed wheel unchanged. Call safe_load()
or select HubSafeLoader/HubCSafeLoader explicitly. Ordinary value aliases are
preserved; recursive merge dependencies raise ConstructorError.

Merge traversal follows PyYAML 6.0.3's ordering (MIT license). Compaction keeps
the first and last occurrence of each identical (key node, value node) pair.
It neither compares key strings nor constructs keys before SafeConstructor.
"""
from __future__ import annotations

from itertools import chain

import yaml
from yaml.constructor import ConstructorError
from yaml.nodes import MappingNode, SequenceNode


def _compact_pairs(pairs):
    """Keep first assignment order and final precedence without alias fan-out.

    Distinct values at the same key are retained, including invalid values that
    SafeConstructor must still reject. Intermediate repeats of an identical node
    pair only repeat cached construction and assignment, so they are redundant.
    """
    occurrences = {}
    for position, pair in enumerate(pairs):
        identity = (id(pair[0]), id(pair[1]))
        previous = occurrences.get(identity)
        if previous is None:
            occurrences[identity] = [position, position, pair]
        else:
            previous[1] = position
    ordered = []
    for first, last, pair in occurrences.values():
        ordered.append((first, pair))
        if last != first:
            ordered.append((last, pair))
    ordered.sort(key=lambda entry: entry[0])
    return [pair for _, pair in ordered]


class _OrderedMergePolicy:
    def __init__(self, stream):
        super().__init__(stream)
        self._hub_flattened = set()
        self._hub_active = set()

    def construct_document(self, node):
        try:
            return super().construct_document(node)
        finally:
            # A Loader also supports load_all; cache only one document's nodes.
            self._hub_flattened.clear()
            self._hub_active.clear()

    def flatten_mapping(self, node):
        if node in self._hub_flattened:
            return
        if node in self._hub_active:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   "found recursive merge", node.start_mark)
        self._hub_active.add(node)
        try:
            sources = []
            local = []
            has_merge = False
            for key_node, value_node in node.value:
                if key_node.tag == "tag:yaml.org,2002:merge":
                    has_merge = True
                    if isinstance(value_node, MappingNode):
                        self.flatten_mapping(value_node)
                        sources.append(value_node.value)
                    elif isinstance(value_node, SequenceNode):
                        sequence_sources = []
                        for subnode in value_node.value:
                            if not isinstance(subnode, MappingNode):
                                raise ConstructorError(
                                    "while constructing a mapping", node.start_mark,
                                    "expected a mapping for merging, but found %s" % subnode.id,
                                    subnode.start_mark)
                            self.flatten_mapping(subnode)
                            sequence_sources.append(subnode.value)
                        # SafeConstructor applies pairs in last-assignment order.
                        # Earlier sources in one merge sequence must win.
                        sources.extend(reversed(sequence_sources))
                    else:
                        raise ConstructorError(
                            "while constructing a mapping", node.start_mark,
                            "expected a mapping or list of mappings for merging, but found %s"
                            % value_node.id, value_node.start_mark)
                else:
                    if key_node.tag == "tag:yaml.org,2002:value":
                        key_node.tag = "tag:yaml.org,2002:str"
                    local.append((key_node, value_node))
            if has_merge:
                sources.append(local)
                # Stream source pairs; never materialize the expanded concatenation.
                node.value = _compact_pairs(chain.from_iterable(sources))
            self._hub_flattened.add(node)
        finally:
            self._hub_active.remove(node)


class HubSafeLoader(_OrderedMergePolicy, yaml.SafeLoader):
    """Pure-Python safe loading with explicit HUB merge-key policy."""


if hasattr(yaml, "CSafeLoader"):
    class HubCSafeLoader(_OrderedMergePolicy, yaml.CSafeLoader):
        """Optional libyaml parser with the same explicit merge-key policy."""
else:
    HubCSafeLoader = None


def safe_load(stream):
    """Load one document using HUB's safe, ordered merge-key contract."""
    return yaml.load(stream, Loader=HubSafeLoader)
