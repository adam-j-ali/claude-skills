#!/bin/bash
# Chrome launcher for HyperFrames on the 2015 MacBook Air (Intel HD 6000, macOS 12).
# HyperFrames hard-codes its Mac GPU flags to ANGLE-Metal (engine browserManager.ts,
# getBrowserGpuArgs "darwin"), which gives NO WebGL on this chip, so 3D falls back to the
# CPU (20 min for 6.7 s of a 3D block, 2026-09-23). ANGLE-OpenGL gives WebGL2 here (probed
# 2026-09-23), so this swaps the flags and execs the real headless shell. Point
# HYPERFRAMES_BROWSER_PATH at this file. Not needed on an Apple Silicon Mac.
REAL="${CHROME_REAL:-$HOME/money/remotion-project/node_modules/.remotion/chrome-headless-shell/mac-x64/chrome-headless-shell-mac-x64/chrome-headless-shell}"
args=()
for a in "$@"; do
  case "$a" in
    --use-angle=metal|--use-angle=swiftshader) args+=("--use-angle=gl") ;;
    --enable-unsafe-swiftshader) ;;
    *) args+=("$a") ;;
  esac
done
exec "$REAL" "${args[@]}"
