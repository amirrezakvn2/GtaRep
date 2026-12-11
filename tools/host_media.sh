#!/usr/bin/env bash
# Host a rendered post on the throwaway branch "media-host", so videos never enter the main branch's history.
#
#   tools/host_media.sh media/2026-12-08-day   -> overwrites media-host with ONE parentless commit holding only
#                                                 reel.mp4 + cover.jpg, and prints the jsDelivr URLs (pinned to it)
#   tools/host_media.sh --clear media/2026-12-08-day
#                                              -> after the post is SENT: overwrites media-host with a tiny
#                                                 placeholder commit and deletes the local folder
#
# Every commit on media-host has no parent, so each overwrite leaves the previous video unreferenced and GitHub
# garbage-collects it. (This environment cannot delete branches, but it can force-push this one.)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

REPO="amirrezakvn2/gtarep"
BR="media-host"

push_commit() {  # $1 = commit
  for i in 1 2 3 4; do
    git push -f origin "$1:refs/heads/$BR" && return 0
    [[ $i == 4 ]] && return 1
    sleep $((2 ** i))
  done
}

orphan_commit() {  # stdin: file list (paths relative to repo root); $1 = message
  local tmp; tmp="$(mktemp -u)"
  local tree
  tree="$(GIT_INDEX_FILE="$tmp" sh -c 'xargs git add -f && git write-tree')"
  rm -f "$tmp"
  echo "$1" | git commit-tree "$tree"
}

if [[ "${1:-}" == "--clear" ]]; then
  DIR="${2:?usage: host_media.sh --clear media/<name>}"
  PH="$(mktemp -d)/README.txt"
  echo "Throwaway branch for @simple_gamer026 reels. Empty between posts." > "$PH"
  BLOB="$(git hash-object -w "$PH")"
  TREE="$(printf '100644 blob %s\tREADME.txt\n' "$BLOB" | git mktree)"
  COMMIT="$(echo "media-host: cleared after posting $(basename "$DIR")" | git commit-tree "$TREE")"
  push_commit "$COMMIT"
  rm -rf "$DIR"
  echo "cleared $BR and deleted local $DIR"
  exit 0
fi

DIR="${1:?usage: host_media.sh media/<name>}"
[[ -f "$DIR/reel.mp4" ]] || { echo "missing $DIR/reel.mp4" >&2; exit 1; }
FILES="$DIR/reel.mp4"
[[ -f "$DIR/cover.jpg" ]] && FILES="$FILES
$DIR/cover.jpg"
COMMIT="$(printf '%s\n' "$FILES" | orphan_commit "media-host: $(basename "$DIR") (throwaway)")"
push_commit "$COMMIT"

echo "branch=$BR"
echo "commit=$COMMIT"
echo "reel=https://cdn.jsdelivr.net/gh/$REPO@$COMMIT/$DIR/reel.mp4"
[[ -f "$DIR/cover.jpg" ]] && echo "cover=https://cdn.jsdelivr.net/gh/$REPO@$COMMIT/$DIR/cover.jpg"
exit 0
