#!/usr/bin/env bash
# Run a command of the artifact inside the Docker container, e.g.:
#   ./docker.sh python test_environment.py
#   ./docker.sh python download.py
#   ./docker.sh python run.py all
# Without a command, opens a shell in the container.
# Mounts key.json (the reviewer key from HotCRP, read-only) and downloads/ from the repository folder,
# and builds the image first if it does not exist yet.
set -euo pipefail
cd "$(dirname "$0")"

IMAGE=beyond-the-top-10k
PROJECT=tracking-atlas-review

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
    docker build -t "$IMAGE" .
fi
mkdir -p downloads

key_args=()
if [ -f key.json ]; then
    key_args=(-v "$PWD/key.json:/credentials/key.json:ro"
              -e GOOGLE_APPLICATION_CREDENTIALS=/credentials/key.json
              -e GOOGLE_CLOUD_PROJECT="$PROJECT")
else
    echo "Note: key.json not found; commands that query BigQuery (test_environment.py, download.py) will fail." >&2
fi

if [ "$#" -eq 0 ]; then
    set -- bash
fi
tty_args=()
if [ -t 0 ] && [ -t 1 ]; then
    tty_args=(-it)
fi

docker run --rm "${tty_args[@]}" --user "$(id -u):$(id -g)" \
    "${key_args[@]}" \
    -v "$PWD/downloads:/artifact/downloads" \
    "$IMAGE" "$@"
