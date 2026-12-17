#!/usr/bin/env bash
# Disposable, local-only reproduction for #2258. Run from a published checkout.
set -euo pipefail

if (( EUID == 0 )) || [[ "$(uname -m)" != x86_64 ]]; then
  echo "Use a non-root x86_64 Linux account with rootless Podman." >&2
  exit 1
fi
command -v podman >/dev/null || { echo "Podman is required." >&2; exit 1; }
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
target="$(git -C "$repo" rev-parse --verify 'HEAD^{commit}')"
[[ "$target" =~ ^[0-9a-f]{40}$ ]]
echo "Testing published commit $target in a disposable Ubuntu container"

# No host mounts, credentials, forwarded ports or system services.
podman run --rm -i --env "TARGET_SHA=$target" docker.io/library/ubuntu:24.04 \
  bash -se <<'CONTAINER'
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq </dev/null
apt-get install -y -qq git curl ca-certificates sudo python3.12-venv nodejs jq </dev/null
if ! id ubuntu >/dev/null 2>&1; then
  useradd --create-home --shell /bin/bash ubuntu
fi
root=/opt/hub-optimus
[[ ! -e "$root" && ! -L "$root" ]]
install -d -m 0755 -o ubuntu -g ubuntu "$root" "$root/shared"

sudo -H -u ubuntu -- bash -se -- "$TARGET_SHA" <<'LAB'
set -euo pipefail
umask 0022
sha="$1"
root=/opt/hub-optimus
cd "$HOME"
git init -q tools
git -C tools fetch -q --no-tags --depth 1 https://github.com/Voxterrae/HUB_Optimus.git "$sha"
git -C tools checkout -q --detach FETCH_HEAD
test "$(git -C tools rev-parse HEAD)" = "$sha"
tools/ops/ec2/hub-ops.sh deploy "$sha"

release="$(readlink -f "$root/current")"
state="$root/shared/RELEASE_STATE"
test "$(git -C "$release" rev-parse HEAD)" = "$sha"
cmp "$release/.hub-deployment/RELEASE_STATE" "$state"
grep -Fx "commit=$sha" "$state"
grep -Fx 'validation_failed=0' "$state"
grep -Fx 'validation_descendants=0' "$state"
grep -E '^validation_(collected|terminal|passed|skipped)=' "$state"
skipped="$(sed -n 's/^validation_skipped=//p' "$state")"
[[ "$skipped" =~ ^[0-9]+$ ]]

# Only install a second launcher on this new, short-lived test host.
install -m 0755 "$release/ops/ec2/hub-core.sh" "$root/shared/bin/hub-core"
"$root/shared/bin/hub-api" &
api_pid=$!
trap 'kill "$api_pid" 2>/dev/null || true; wait "$api_pid" 2>/dev/null || true' EXIT
url=http://127.0.0.1:8080
curl -fs --retry 8 --retry-connrefused --retry-delay 1 --max-time 5 "$url/health" \
  | jq -e '.status == "ok"'
curl -fsS --max-time 10 "$url/status" | jq -e --arg sha "$sha" \
  '.running_commit == $sha and .configured_current_commit == $sha'
curl -fsS --max-time 60 -H 'Content-Type: application/json' \
  --data-binary "@$release/examples/semantic_engine/case_minimal.json" "$url/analyze" \
  | jq -er 'select(.status == "ok") | .run_id | strings | select(length > 0)'
/usr/bin/python3 -I tools/ops/ec2/verify-release-worktree.py "$release" "$sha" \
  --allow-generated .venv --allow-generated .hub-deployment
if [[ "$skipped" = 0 ]]; then
  echo "PASS fresh Linux release $sha"
else
  echo "DEPLOY_OK $sha | PARTIAL TEST COVERAGE | skipped=$skipped"
fi
LAB
CONTAINER
