#!/bin/sh
set -eu
cd "$(dirname "$0")"
P="$PWD"
node pack.mjs --legacy
cd "${CHATCUT_KIT:-kit}"
node author.mjs check "$P/src"
node author.mjs build "$P/src" --out "$P/Blender.chatcutplugin"
