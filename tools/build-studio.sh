#!/usr/bin/env bash
# Builds the Studio from the product repo into studio/ so it is served at https://buildaharness.com/studio/
# Usage: tools/build-studio.sh [path-to-product-repo]   (default: a fresh clone in a temp folder)
# Then review `git diff --stat studio/` and commit. studio/ is generated: do not edit it by hand.
set -euo pipefail
PAGES="$(cd "$(dirname "$0")/.." && pwd)"
REPO="${1:-}"
if [ -z "$REPO" ]; then
  REPO="$(mktemp -d)/buildaharness"
  git clone --depth 1 https://github.com/3IVIS/buildaharness "$REPO"
fi
cd "$REPO"
npm install --no-audit --no-fund
# the starting apps are generated from the packages, so build those first (same list CI uses for bah)
npm run build -w spec
npm run build:harness
npm run build:runtime
npm run build:app-node
npm run build -w packages/nodes
npm run build -w packages/app-generator
npm run build -w packages/project
node scripts/build-templates.mjs
# the in-tab compiler needs the vendored library modules and esbuild.wasm
node scripts/build-vendor.mjs
VITE_STUDIO_ONLY=1 npx vite build --base /studio/ --outDir "$PAGES/studio" --emptyOutDir
# the older canvas workspace (sign-in) is not part of this build: open the Studio, and hide links that lead to it
python3 - "$PAGES/studio/index.html" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read()
tag='<script>\n/* hosted Studio: the older canvas workspace needs a sign-in and is not part of this build, so keep every view inside the Studio */\n(function(){\n  var OK=/^#(start|apps|key|import|run(\\/.*)?|build|design|compare|audit|canvas)$/;\n  function guard(){ if(!OK.test(location.hash)) location.replace(location.pathname+\'#start\'); }\n  guard(); addEventListener(\'hashchange\',guard);\n  function hide(){ [].forEach.call(document.querySelectorAll(\'a[href="#"]\'),function(a){a.hidden=true;a.style.display=\'none\'}); }\n  new MutationObserver(hide).observe(document.documentElement,{childList:true,subtree:true}); hide();\n})();\n</script>'
assert '<head>' in s
meta="""<title>The Studio | Build A Harness</title>
    <meta name="description" content="Try a small AI app in your browser: it asks before it changes anything, can undo, and stops at a spending cap. No install, no account. Early alpha." />
    <link rel="canonical" href="https://buildaharness.com/studio/" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="https://buildaharness.com/studio/" />
    <meta property="og:site_name" content="Build A Harness" />
    <meta property="og:title" content="The Studio: build, run and check small AI apps in your browser" />
    <meta property="og:description" content="Approval before changes, undo and spending caps. No install, no account. Early alpha." />
    <meta property="og:image" content="https://buildaharness.com/og-image.png" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="The Studio: build, run and check small AI apps in your browser" />
    <meta name="twitter:image" content="https://buildaharness.com/og-image.png" />"""
assert '<title>buildaharness</title>' in s
s=s.replace('<title>buildaharness</title>',meta,1)
open(p,'w').write(s.replace('<head>','<head>\n    '+tag,1))
PY
# the build empties studio/, which also holds the generated About page: write it again
python3 "$PAGES/tools/platform-pages/generate.py"
printf 'Built from https://github.com/3IVIS/buildaharness at %s on %s\n' "$(git rev-parse --short HEAD)" "$(date -u +%F)" > "$PAGES/studio/BUILD.txt"
echo "Studio written to $PAGES/studio"
