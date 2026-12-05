"""Bounded merge expansion and precedence contract for HUB YAML tooling."""
import gc
import unittest
import weakref

import yaml
from yaml.constructor import ConstructorError

from tools.yaml_contract import HubCSafeLoader, HubSafeLoader, safe_load


LOADERS = [loader for loader in (HubSafeLoader, HubCSafeLoader) if loader is not None]


class MergeContract(unittest.TestCase):
    def test_public_safe_load_preserves_merge_precedence(self):
        self.assertEqual(
            safe_load("out: {<<: [{priority_long: 1}, {priority_long: 2}]}"),
            {"out": {"priority_long": 1}},
        )

    def test_first_merge_source_wins_for_short_and_long_keys_in_both_orders(self):
        # Dropping reverse source order gives the last source priority.
        for loader in LOADERS:
            for key in ("x", "priority_long"):
                for values, expected in (((1, 2), 1), ((2, 1), 2)):
                    with self.subTest(loader=loader.__name__, key=key, values=values):
                        document = f"out: {{<<: [{{{key}: {values[0]}}}, {{{key}: {values[1]}}}]}}"
                        self.assertEqual(yaml.load(document, Loader=loader)["out"], {key: expected})

    def test_nested_explicit_override_survives_short_and_long_keys(self):
        # Interned-string deduplication loses the nested explicit short key.
        for loader in LOADERS:
            for key in ("x", "priority_long"):
                with self.subTest(loader=loader.__name__, key=key):
                    document = (f"base: &base {{{key}: 0}}\n"
                                f"override: &override {{<<: *base, {key}: 1}}\n"
                                "out: {<<: *override}\n")
                    self.assertEqual(yaml.load(document, Loader=loader)["out"], {key: 1})

    def test_repeated_sources_preserve_insertion_order_and_aliased_key_priority(self):
        # Keeping only the first or last copy loses priority or key order.
        document = ("a: &a {&key shared: 1, alpha: 10}\n"
                    "b: &b {*key: 2, beta: 20}\n"
                    "out: {<<: [*a, *b, *a], gamma: 30}\n")
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                actual = yaml.load(document, Loader=loader)["out"]
                self.assertEqual(list(actual.items()),
                                 [("shared", 1), ("alpha", 10), ("beta", 20), ("gamma", 30)])

    def test_equivalent_typed_keys_keep_first_key_type_and_last_value(self):
        # String-based key comparison would conflate or separate typed keys incorrectly.
        cases = [
            ("out: {<<: {1: base, other: 2}, true: local}", int, "local"),
            ("out: {<<: [{true: first}, {1: second}]}", int, "first"),
            ("out: {<<: [{1: first}, {1.0: second}]}", float, "first"),
        ]
        for loader in LOADERS:
            for document, key_type, expected in cases:
                with self.subTest(loader=loader.__name__, document=document):
                    result = yaml.load(document, Loader=loader)["out"]
                    first_key = next(iter(result))
                    self.assertIs(type(first_key), key_type)
                    self.assertEqual(result[first_key], expected)

    def test_last_direct_merge_then_explicit_override_precedence(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                result = yaml.load("out: {<<: {same: 1}, <<: {same: 2}, own: 3}", Loader=loader)
                self.assertEqual(result["out"], {"same": 2, "own": 3})
                result = yaml.load("out: {<<: {same: 1}, <<: {same: 2}, same: 3}", Loader=loader)
                self.assertEqual(result["out"], {"same": 3})

    def test_shadowed_unknown_values_are_not_silently_discarded(self):
        # Deduplication must not hide a distinct invalid value at the same aliased key.
        documents = [
            "out: {&k x: !unknown bad, *k: ok}",
            "out: {<<: [{&k x: ok}, {*k: !unknown bad}]}",
        ]
        for loader in LOADERS:
            for document in documents:
                with self.subTest(loader=loader.__name__, document=document):
                    with self.assertRaises(ConstructorError):
                        yaml.load(document, Loader=loader)

    def test_invalid_merge_shapes_raise_constructor_error(self):
        for loader in LOADERS:
            for document in ("out: {<<: 3}", "out: {<<: [{k: 1}, 2]}", "out: {<<: [[1, 2]]}"):
                with self.subTest(loader=loader.__name__, document=document):
                    with self.assertRaises(ConstructorError):
                        yaml.load(document, Loader=loader)

    def test_unhashable_keys_are_not_hidden_by_merges(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                with self.assertRaises(ConstructorError):
                    yaml.load("out: {<<: {? [a, b]: 1}}", Loader=loader)

    def test_python_object_tags_remain_rejected(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                with self.assertRaises(ConstructorError):
                    yaml.load("out: !!python/tuple [1, 2]", Loader=loader)

    def test_recursive_merges_raise_controlled_error(self):
        # The explicit HUB contract rejects merge cycles, rather than recursing forever.
        documents = [
            "&a {x: 1, <<: *a}",
            "&a {x: 1, <<: &b {y: 2, <<: *a}}",
            "&a {x: 1, <<: [*a]}",
        ]
        for loader in LOADERS:
            for document in documents:
                with self.subTest(loader=loader.__name__, document=document):
                    with self.assertRaisesRegex(ConstructorError, "recursive merge"):
                        yaml.load(document, Loader=loader)

    def test_recursive_value_aliases_still_work(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                result = yaml.load("&root {self: *root, value: 1}", Loader=loader)
                self.assertIs(result["self"], result)
                self.assertEqual(result["value"], 1)
                result = yaml.load("base: &b {self: *b}\nout: {<<: *b}", Loader=loader)
                self.assertIs(result["out"]["self"], result["base"])

    def test_quoted_merge_text_and_value_tag_keep_normal_meaning(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                self.assertEqual(yaml.load("{'<<': literal, =: equals}", Loader=loader),
                                 {"<<": "literal", "=": "equals"})

    def test_shared_source_is_not_overwritten_by_sibling_override(self):
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                result = yaml.load("base: &b {x: 1}\nleft: {<<: *b, x: 2}\nright: {<<: *b}", Loader=loader)
                self.assertEqual(result, {"base": {"x": 1}, "left": {"x": 2}, "right": {"x": 1}})

    def test_duplicate_alias_fanout_remains_bounded(self):
        # A reintroduction of unbounded repeated-pair extension produces 2047 pairs.
        expected = {"key0": 0, "key1": 1, "key2": 2, "key3": 3, "key4": 4,
                    "key5": 5, "key6": 6, "key7": 7, "key8": 8, "key9": 9, "key10": 10}
        for loader in LOADERS:
            for shape in ("sequence", "direct"):
                with self.subTest(loader=loader.__name__, shape=shape):
                    lines = ["v0: &v0 {key0: 0}"]
                    for level in range(1, 11):
                        previous = level - 1
                        merge = (f"<<: [*v{previous}, *v{previous}]" if shape == "sequence"
                                 else f"<<: *v{previous}, <<: *v{previous}")
                        lines.append(f"v{level}: &v{level} {{{merge}, key{level}: {level}}}")
                    lines.append("out: {<<: *v10}")
                    sizes = []
                    class ObservedLoader(loader):
                        def flatten_mapping(self, node):
                            super().flatten_mapping(node)
                            sizes.append(len(node.value))
                    result = yaml.load("\n".join(lines), Loader=ObservedLoader)
                    self.assertEqual(result["out"], expected)
                    self.assertLessEqual(max(sizes), 22)

    def test_parsed_nodes_do_not_accumulate_between_documents(self):
        # Caching completed nodes across load_all documents would retain every input tree.
        for loader in LOADERS:
            with self.subTest(loader=loader.__name__):
                references = []
                class ObservedLoader(loader):
                    def flatten_mapping(self, node):
                        references.append(weakref.ref(node))
                        super().flatten_mapping(node)
                instance = ObservedLoader("a: &a {x: 1}\nb: {<<: *a}\n---\nc: 2\n")
                try:
                    self.assertEqual(instance.get_data(), {"a": {"x": 1}, "b": {"x": 1}})
                    gc.collect()
                    self.assertTrue(all(ref() is None for ref in references))
                    self.assertEqual(instance.get_data(), {"c": 2})
                finally:
                    instance.dispose()


if __name__ == "__main__":
    unittest.main(verbosity=2)
