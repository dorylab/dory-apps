set -euo pipefail
commit=$(git rev-parse HEAD)
revision=$(jq -er .revision out/catalog-v5.json)
tag="catalog-$revision"
previous=$(gh release view --json tagName --jq .tagName)
if [[ "$previous" == "$tag" ]]; then
    gh release download "$tag" -p SHA256SUMS -D "$RUNNER_TEMP"
    cmp out/SHA256SUMS "$RUNNER_TEMP/SHA256SUMS"
    exit 0
fi
[[ "$previous" == "catalog-$((revision - 1))" ]]
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/main" --jq .sha)" == "$commit" ]]
if ! gh release view "$tag" >/dev/null 2>&1; then
    gh release create "$tag" --draft --target "$commit" --notes-file catalog/notes.md
fi
[[ "$(gh release view "$tag" --json isDraft --jq .isDraft)" == true ]]
gh release upload "$tag" out/* --clobber
gh release view "$tag" --json assets --jq '.assets[] | [.digest[7:],.name] | join("  ")' | sort > "$RUNNER_TEMP/uploaded"
(cd out && sha256sum * | sort) | diff - "$RUNNER_TEMP/uploaded"
gh release edit "$tag" --target "$commit" --title "Dory App Center · revision $revision" --notes-file catalog/notes.md --draft=false --latest
