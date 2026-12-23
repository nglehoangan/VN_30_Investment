#!/bin/bash
set -euo pipefail
w=docs/maintenance/vcb-20261130/f2-release
shasum -a 256 -c "$w/SHA256SUMS"
stage=$(mktemp -d "${TMPDIR:-/tmp}/f2-check.XXXXXXXX")
echo "Isolated directory $stage"
cp -R src tsconfig.json "$stage/"
cp "$w/narrow.json" "$stage/"
ln -s "$PWD/node_modules" "$stage/node_modules"
patch -s -d "$stage" -p1 < "$w/successor.patch"
(cd "$stage" && shasum -a 256 -c - && node_modules/.bin/tsc -p narrow.json) < "$w/POSTIMAGE"
node --experimental-sqlite --import tsx "$w/test.mjs" "$stage"
node_modules/.bin/vitest run tests/unit/d2-availability.test.ts
