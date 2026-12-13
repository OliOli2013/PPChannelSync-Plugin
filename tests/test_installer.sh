#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
P="$(mktemp -d)"
trap 'rm -rf "$P"' EXIT
export PATH="$P:$PATH" TEST_ROOT="$P"
cat > "$P/curl" <<'MOCK'
#!/bin/sh
set -eu
while [ "$1" != -o ]; do shift; done
cp "$(basename "$(dirname "$3")" | sed 's/^main$/./')/$(basename "$3")" "$2"
if [ "$3" != "https://raw.githubusercontent.com/OliOli2013/PPChannelSync-Plugin/main/update.json" ] && [ -n "$CORRUPT" ]; then
    echo invalid >> "$2"
fi
MOCK
cat > "$P/dpkg" <<'MOCK'
#!/bin/sh
set -eu
case "$0 $*" in
    *"dpkg -i "*.deb) echo deb > "$TEST_ROOT/result";;
    *"opkg install --force-reinstall "*.ipk) echo ipk > "$TEST_ROOT/result";;
    *) exit 2;;
esac
MOCK
chmod +x "$P/curl" "$P/dpkg"
cp "$P/dpkg" "$P/opkg"
for ext in ipk deb; do
    CORRUPT='' sh installer.sh
    test "$(cat "$P/result")" = "$ext"
    rm "$P/result"
    if CORRUPT=yes sh installer.sh; then exit 1; fi
    test ! -f "$P/result"
    rm -f "$P/opkg"
done
