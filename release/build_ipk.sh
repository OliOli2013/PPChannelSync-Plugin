#!/bin/sh
set -eu
umask 022
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PLUGIN=usr/lib/enigma2/python/Plugins/Extensions/PPChannelSync
VERSION="$(sed -n 's/^PLUGIN_VERSION = "\([0-9.]*\)"$/\1/p' "$ROOT/$PLUGIN/plugin.py")"
printf '%s\n' "$VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
trap 'exit 1' INT TERM HUP
CONTROL="$BUILD/control"
DATA="$BUILD/data"
NAME="enigma2-plugin-extensions-ppchannelsync_""$VERSION""_all"

mkdir -p "$CONTROL" "$DATA/$PLUGIN" "$ROOT/packages"
for file in __init__.py plugin.py aio_channels.py plugin.png qr.png; do
    install -m 644 "$ROOT/$PLUGIN/$file" "$DATA/$PLUGIN/$file"
done

cat > "$CONTROL/control" <<CONTROL
Package: enigma2-plugin-extensions-ppchannelsync
Version: $VERSION
Section: base
Priority: optional
Architecture: all
Maintainer: by Pawel Pawelek <aio-iptv@wp.pl>
Depends: enigma2
Description: PP Channel Sync $VERSION - multi-satellite correction, lamedb4/lamedb5, backup and rollback, Python 2/3
CONTROL

cat > "$CONTROL/postinst" <<'POSTINST'
#!/bin/sh
PLUGIN_DIR="${D:-${PKG_ROOT:-${DPKG_ROOT:-}}}/usr/lib/enigma2/python/Plugins/Extensions/PPChannelSync"
rm -rf "$PLUGIN_DIR/__pycache__" 2>/dev/null || true
rm -f "$PLUGIN_DIR"/*.pyc "$PLUGIN_DIR"/*.pyo 2>/dev/null || true
exit 0
POSTINST
chmod 755 "$CONTROL/postinst"
printf '2.0\n' > "$BUILD/debian-binary"
# OpenPLi opkg-build and dpkg both accept this ar container with gzip tar members.
(
  cd "$BUILD"
  for dir in control data; do
    tar --format=gnu --sort=name --mtime=@0 --owner=0 --group=0 -czf "$dir.tar.gz" -C "$dir" .
  done
  ar rcD package debian-binary control.tar.gz data.tar.gz >/dev/null
)
cd "$ROOT/packages"
for ext in ipk deb; do
  cp "$BUILD/package" "$NAME.$ext"
  sha256sum "$NAME.$ext" > "$NAME.$ext.sha256"
  echo "$ROOT/packages/$NAME.$ext"
done
