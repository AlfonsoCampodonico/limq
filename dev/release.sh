#!/bin/sh
# Build a release into dist/:
#   LIMEN=path/to/limen dev/release.sh
#
# limq for Linux (x86-64 and arm64, one static file) and macOS (arm64), each
# in a .tar.gz, the Linux ones as .deb packages too, and SHA256SUMS over them.
# The version is the one in main.lmn. It needs a Limen that has
# `limen build --grant` (newer than 0.9.20), Zig on the PATH, and dpkg-deb.
set -e
cd "$(dirname "$0")/.."
limen=${LIMEN:-limen}
v=$(sed -n 's/^fn version() -> Str { "\(.*\)" }$/\1/p' main.lmn)
[ -n "$v" ] || { echo "release.sh: no version() in main.lmn" >&2; exit 1; }
rm -rf dist && mkdir dist
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}"

pack() { # limen's target, the name in the files
  at="$d/limq-$v-$2"
  mkdir -p "$at"
  "$limen" build main.lmn --target "$1" -o "$at/limq" --grant fs=args:ro --grant 'env=*'
  cp README.md LICENSE THIRD-PARTY.txt "$at/"
  tar -C "$d" --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$SOURCE_DATE_EPOCH" -c "limq-$v-$2" | gzip -9 -n > "dist/limq-$v-$2.tar.gz"
}

deb() { # Debian's name of the processor
  root="$d/deb-$1"
  mkdir -p "$root/DEBIAN" "$root/usr/bin" "$root/usr/share/doc/limq"
  install -m 0755 "$d/limq-$v-linux-$1/limq" "$root/usr/bin/limq"
  install -m 0644 README.md "$root/usr/share/doc/limq/README.md"
  { cat LICENSE; echo; echo; cat THIRD-PARTY.txt; } > "$root/usr/share/doc/limq/copyright"
  chmod 0644 "$root/usr/share/doc/limq/copyright"
  cat > "$root/DEBIAN/control" <<CTL
Package: limq
Version: $v
Architecture: $1
Maintainer: Limen <hello@limen-lang.org>
Installed-Size: $(du -sk "$root/usr" | cut -f1)
Section: utils
Priority: optional
Homepage: https://github.com/AlfonsoCampodonico/limq
Description: jq's filter language over JSON and YAML
 limq runs jq filters on JSON and YAML. Editing a YAML file keeps its
 comments and layout. It can read only the files its command line names.
CTL
  dpkg-deb -Zxz --build --root-owner-group "$root" "dist/limq_${v}_$1.deb"
}

pack linux-x86_64 linux-amd64
pack linux-arm64 linux-arm64
pack macos-arm64 macos-arm64
deb amd64
deb arm64
(cd dist && sha256sum limq* > SHA256SUMS && cat SHA256SUMS)
