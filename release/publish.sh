#!/bin/bash
# Publishes Tiana 1.0.2 on GitHub: creates the repo (if missing) and uploads the
# release asset. Needs a token with repo scope (classic) or Contents+Administration
# write on xsynth48 (fine-grained). Usage:
#   GITHUB_TOKEN=xxx bash release/publish.sh
set -euo pipefail
: "${GITHUB_TOKEN:?set GITHUB_TOKEN}"
OWNER=${OWNER:-xsynth48}
REPO=${REPO:-tiana}
TAG=${TAG:-v1.0.2}
ZIP=$(ls dist/Tiana-*-win64.zip | head -1)
API=https://api.github.com
H=(-H "Authorization: Bearer $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28")

echo "== repo =="
code=$(curl -s -o /tmp/repo.json -w '%{http_code}' "${H[@]}" "$API/repos/$OWNER/$REPO")
if [ "$code" = "404" ]; then
  curl -sS "${H[@]}" -X POST "$API/user/repos" \
    -d "{\"name\":\"$REPO\",\"description\":\"ChatGPT, Claude, Gemini, Grok, DeepSeek et Telegram dans une seule fenetre Windows\",\"private\":true}" > /tmp/repo.json
  echo "created $OWNER/$REPO"
else
  echo "repo exists"
fi

echo "== initial commit (releases need a commit) =="
if [ "$(curl -s -o /dev/null -w '%{http_code}' "${H[@]}" "$API/repos/$OWNER/$REPO/contents/README.md")" = "404" ]; then
  B64=$(base64 -w0 README.md)
  curl -sS "${H[@]}" -X PUT "$API/repos/$OWNER/$REPO/contents/README.md" \
    -d "{\"message\":\"Tiana 1.0.2\",\"content\":\"$B64\"}" > /tmp/commit.json
  python3 -c 'import json;d=json.load(open("/tmp/commit.json"));print("commit:",(d.get("commit") or {}).get("sha") or d)'
fi

echo "== release =="
code=$(curl -s -o /tmp/rel.json -w '%{http_code}' "${H[@]}" "$API/repos/$OWNER/$REPO/releases/tags/$TAG")
if [ "$code" = "404" ]; then
  BODY=$(python3 -c 'import json,sys; print(json.dumps({"tag_name":"'"$TAG"'","name":"Tiana 1.0.2","body":open("release/RELEASE-NOTES.md").read(),"draft":False,"prerelease":False}))')
  curl -sS "${H[@]}" -X POST "$API/repos/$OWNER/$REPO/releases" -d "$BODY" > /tmp/rel.json
fi
REL_ID=$(python3 -c 'import json;print(json.load(open("/tmp/rel.json"))["id"])')
echo "release id $REL_ID"

echo "== asset =="
NAME=$(basename "$ZIP")
curl -sS "${H[@]}" -H "Content-Type: application/zip" \
  --data-binary "@$ZIP" \
  "https://uploads.github.com/repos/$OWNER/$REPO/releases/$REL_ID/assets?name=$NAME" > /tmp/asset.json
python3 -c 'import json;d=json.load(open("/tmp/asset.json"));print("uploaded", d.get("browser_download_url") or d)'
