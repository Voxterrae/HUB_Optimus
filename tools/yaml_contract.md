# YAML merge contract for repository tooling

Repository tests that construct YAML mappings use
`from tools.yaml_contract import safe_load`. This helper explicitly selects
`HubSafeLoader`, a subclass of PyYAML's safe loader. `HubCSafeLoader` applies the
same policy when the optional libyaml extension is present.

PyYAML 6.0.4 avoids exponential expansion of repeated merge aliases, but its
deduplication changes precedence for merge sequences and nested explicit
overrides. The helper keeps the official PyYAML wheel, installed package and
SHA-256 dependency lock intact. It does not patch `yaml.safe_load` globally.
Calling the upstream loader directly still has the upstream behavior.

## Preserved behavior

- An earlier mapping in one `<<: [first, second]` sequence has priority.
- Explicit keys override merged keys, including through another merge.
- Ordinary duplicate keys, insertion order, typed keys, aliases and validation
  of overwritten values retain the established safe-constructor behavior.
- Ordinary recursive value aliases remain supported. Recursive **merge**
  dependencies raise `ConstructorError`; their precedence is not inferred.
- Python object constructors remain unavailable.

The traversal follows the merge order in PyYAML 6.0.3. For each identical
`(key node, value node)` pair it retains the first and last occurrence. The
first preserves insertion and construction order; the last preserves the
final assignment. Intermediate repetitions only repeat cached construction.
Distinct values at the same key are retained, so invalid overwritten values
cannot disappear silently.

With `P` distinct source pairs reachable from a mapping, its flattened list
contains at most `2P` entries. Completed mappings are cached for one document,
and source lists are streamed instead of concatenated into an exponentially
large intermediate list. This prevents repeated-alias expansion; it does not
claim a universal time or memory limit for arbitrary YAML input.

## Regression and compatibility checks

Run the permanent value, validation and expansion tests with the installed
dependency set:

```bash
python -m pytest -q tests/test_yaml_contract.py
```

The tests exercise the pure Python loader first and the C parser when present.
Expansion checks assert the size of the intermediate representation, avoiding
machine-dependent timing thresholds. Existing packaging, lock and installed
dependency tests remain part of the integration gate.

The helper is repository test tooling. Admin Gateway tests import it from the
repository checkout; the product runtime and its dependency contract do not
change. Tests using `BaseLoader`, or inspecting composed nodes without
constructing mappings, retain their existing APIs.

Retire this adapter only after an exact replacement wheel passes both the
expansion and precedence groups, the repository suite, and the protected
integration controls. A version bump alone is insufficient evidence.

References: [YAML merge precedence](https://yaml.org/type/merge.html),
[upstream regression](https://github.com/yaml/pyyaml/issues/1013), and
[upstream proposed correction](https://github.com/yaml/pyyaml/pull/1018).
The upstream MIT notice is retained in `yaml_contract.py`.
