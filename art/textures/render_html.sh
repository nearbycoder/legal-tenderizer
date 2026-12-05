#!/bin/zsh
# usage: render_html.sh in.html out.png width height
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --force-color-profile=srgb --default-background-color=00000000 --user-data-dir="${TMPDIR:-/tmp}/lt-chrome" --screenshot="$2" --window-size=$3,$4 "file://${1:A}" 2>/dev/null
