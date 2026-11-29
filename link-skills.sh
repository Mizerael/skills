#!/usr/bin/env bash
set -euo pipefail

repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"

if [[ -L "$skills_dir" ]]; then
  printf 'Remove the skills directory symlink first: %s\n' "$skills_dir" >&2
  exit 1
fi

mkdir -p -- "$skills_dir"
for skill in "$repo_dir"/*/; do
  [[ -f "${skill}SKILL.md" ]] || continue
  name=$(basename -- "$skill")
  target="$skills_dir/$name"
  if [[ -L "$target" && $(readlink -- "$target") == "${skill%/}" ]]; then
    continue
  fi
  ln -sT -- "${skill%/}" "$target"
done
