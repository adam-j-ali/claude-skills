#!/bin/zsh
# Run a headless-browser job once fewer than SOLO_HEADLESS_MAX (default 6) headless browsers are running on this Mac,
# from any session.
#   solo-headless.sh node drive.mjs http://127.0.0.1:8731/ --actions steps.json
# Waits up to 3 minutes, then refuses. The limit was one on the 8 GB 2015 Air (two at once crashed it Aug 11 and very
# likely Oct 21 2026). On the new MacBook Pro (M5 Pro, 24 GB) eight headless browsers each loading a heavy page left free
# memory at 74%, unchanged (measured Nov 24 2026), so the default is six. See ~/.claude/reference/chrome-and-browsers.md.
max=${SOLO_HEADLESS_MAX:-6}
running() { pgrep -fl -- "--headless" 2>/dev/null | grep -vc -- "--type=" ; }
for i in {1..90}; do
  if [ "$(running)" -lt "$max" ]; then exec "$@"; fi
  sleep 2
done
echo "solo-headless: $max headless browsers kept running for 3 minutes; not starting" >&2
exit 3
