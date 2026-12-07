#!/usr/bin/env bash
# Deploy a static site folder to Netlify (free), enabling Forms if a form exists.
# Usage: deploy-netlify.sh <dist-dir> <site-name> [account-slug]
#   <dist-dir>     the BUILT output folder, named dist (make-dist.py, then prune-dist.py),
#                  holding index.html. A project root is refused: see the guard below.
#   <site-name>    desired subdomain → <site-name>.netlify.app
#   [account-slug] Netlify team slug (optional; omit to use the default team)
#
# Idempotent: reuses the site if <site-name> already exists. Login is interactive
# the first time — if not logged in, the script stops and asks the user to run
# `netlify login` themselves (browser auth can't be scripted here).
# It installs nothing: with no netlify CLI it prints how to install and exits 1.
# Deploying is outward-facing: ask before running it, every time.
set -euo pipefail

USAGE="usage: deploy-netlify.sh <dist-dir> <site-name> [account-slug]"
DIR="${1:?$USAGE}"
NAME="${2:?$USAGE}"
ACCOUNT="${3:-}"

# 0. Refuse anything that isn't a built output folder. Deploying a project root
#    publishes research/, build scripts, .env and every source file to the world.
if [ ! -d "$DIR" ]; then
  echo "Refusing: '$DIR' is not a folder." >&2; exit 1
fi
REAL="$(cd "$DIR" && pwd -P)"
why=""
[ "$(basename "$REAL")" = "dist" ] || why="it is named '$(basename "$REAL")', not dist"
for f in package.json build src .git research .env node_modules; do
  if [ -e "$REAL/$f" ]; then
    why="${why:+$why; }it contains $f (a project root, not a built output)"
  fi
done
[ -f "$REAL/index.html" ] || why="${why:+$why; }it has no index.html"
if [ -n "$why" ]; then
  echo "Refusing to deploy $REAL: $why." >&2
  echo "Build the publish folder first (make-dist.py, then prune-dist.py) and pass that dist/." >&2
  exit 1
fi
DIR="$REAL"

# 1. Require the CLI. Installing is the owner's call, so say how and stop.
if ! command -v netlify >/dev/null 2>&1; then
  echo "netlify CLI not found. To install it (ask first):  npm i -g netlify-cli" >&2
  echo "then log in with:  netlify login   and re-run this script." >&2
  exit 1
fi

# 2. Require an authenticated session.
if ! netlify status >/dev/null 2>&1; then
  echo "Not logged in to Netlify. Please run:  netlify login" >&2
  echo "(interactive browser auth — then re-run this script)" >&2
  exit 1
fi

# 3. Create the site (reuse if the name is taken by this account).
if [ -n "$ACCOUNT" ]; then
  netlify sites:create --name "$NAME" --account-slug "$ACCOUNT" 2>/dev/null \
    || echo "Site '$NAME' exists or name taken — continuing with existing."
else
  netlify sites:create --name "$NAME" 2>/dev/null \
    || echo "Site '$NAME' exists or name taken — continuing with existing."
fi

# 4. First production deploy.
netlify deploy --prod --dir "$DIR" --site "$NAME"

# 5. If the site has an HTML form, enable form detection and redeploy.
if grep -riqE 'data-netlify="true"|netlify[[:space:]]+name=|<form[^>]*netlify' "$DIR" 2>/dev/null; then
  # Netlify's API takes a site's id OR its domain wherever a {site_id} is asked for
  # (docs.netlify.com/api/get-started), not the bare site name, so ask by domain.
  SITE_ID="$(netlify api getSite --data "{\"site_id\":\"$<client>.netlify.app\"}" 2>/dev/null \
    | grep -oE '"id"[: ]*"[^"]+"' | head -1 | grep -oE '[0-9a-f-]{36}')" || true
  if [ -n "${SITE_ID:-}" ]; then
    echo "HTML form detected — enabling Netlify Forms..."
    netlify api updateSite --data \
      "{\"site_id\":\"$SITE_ID\",\"body\":{\"processing_settings\":{\"html\":{\"pretty_urls\":false},\"ignore_html_forms\":false}}}" >/dev/null
    # Shape per deploy.md "Netlify processing settings: two traps": updateSite ignores every field outside
    # "body" without an error, and ignore_html_forms sits beside html, where Netlify returns it.
    netlify deploy --prod --dir "$DIR" --site "$NAME"   # redeploy so the form registers
    echo "Form enabled. Add an email notification with createHookBySiteId (see deploy.md)."
  else
    echo "Could not resolve site id; enable forms manually (see deploy.md)."
  fi
fi

echo "Done → https://${NAME}.netlify.app"
