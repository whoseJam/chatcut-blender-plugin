#!/bin/sh
set -eu
cd "$(dirname "$0")"
P="$PWD"
node -e 'const fs=require("fs"); fs.writeFileSync("src/scripts.ts",["Wave","render"].map(k=>"export const "+k+" = "+JSON.stringify(fs.readFileSync(k+".py","utf8"))).join("\n")+"\n")'
cd "${CHATCUT_KIT:-kit}"
node author.mjs check "$P/src"
node author.mjs build "$P/src" --out "$P/Blender.chatcutplugin"
