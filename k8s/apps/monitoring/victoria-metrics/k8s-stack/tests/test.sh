#!/usr/bin/env bash
set -euo pipefail

test_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
test_tmp=$(mktemp -d)
trap 'rm -rf -- "$test_tmp"' EXIT

# Select the HelmRelease in a separate pass: yq still constructs the rule group
# for the file's other documents, and promtool reads only the first document.
yq 'select(.kind == "HelmRelease")' "$test_dir/../helmrelease.yaml" |
  yq '.spec.values.defaultRules.rules | {"groups": [{"name": "default-rules", "rules": [
    .TargetDown.spec + {"alert": "TargetDown"},
    .NodeMemoryHighUtilization.spec + {"alert": "NodeMemoryHighUtilization"}
  ]}]}' \
  > "$test_tmp/rules.yaml"
yq '.spec' "$test_dir/../node-memory.yaml" > "$test_tmp/memory.yaml"
cp "$test_dir/rules.test.yaml" "$test_tmp/tests.yaml"
cd "$test_tmp"
promtool test rules tests.yaml
