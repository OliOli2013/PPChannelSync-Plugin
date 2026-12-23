#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
P="$(mktemp -d)"
trap 'rm -rf "$P"' EXIT
# Restrict PATH so a failed mock never calls a real package manager.
for tool in sh cat chmod mktemp rm sed grep cut cp sha256sum basename dirname; do
    ln -s "$(command -v "$tool")" "$P/$tool"
done
export PATH="$P" TEST_ROOT="$P"
MOCK_VERSION="$(sed -n 's/^  "version": "\([^"]*\)".*/\1/p' update.json)"
export MOCK_VERSION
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
    *"opkg install "*.ipk) echo ipk > "$TEST_ROOT/result";;
    *"opkg --force-reinstall install "*.ipk) echo reinstall > "$TEST_ROOT/result";;
    *"opkg status enigma2-plugin-extensions-ppchannelsync"|*"dpkg -s enigma2-plugin-extensions-ppchannelsync")
        if [ ! -f "$TEST_ROOT/result" ]; then
            [ -n "$PREVIOUS" ] || exit 1
            printf 'Status: install user installed\nVersion: %s\n' "$PREVIOUS"
            exit 0
        fi
        printf 'Status: %s\nVersion: %s\n' "$STATUS" "$MOCK_VERSION";;
    *) exit 2;;
esac
MOCK
chmod +x "$P/curl" "$P/dpkg"
cp "$P/dpkg" "$P/opkg"
export CORRUPT="" STATUS="install ok installed" PREVIOUS=""
PREVIOUS="$MOCK_VERSION" sh installer.sh
test "$(cat "$P/result")" = reinstall
rm "$P/result"
PREVIOUS=2.1.2 sh installer.sh
test "$(cat "$P/result")" = ipk
rm "$P/result"
for ext in ipk deb; do
    for status in "install ok installed" "install user installed"; do
        STATUS="$status" sh installer.sh
        test "$(cat "$P/result")" = "$ext"
        rm "$P/result"
    done
    if CORRUPT=yes sh installer.sh; then exit 1; fi
    test ! -f "$P/result"
    if STATUS="install ok unpacked" sh installer.sh; then exit 1; fi
    if MOCK_VERSION=0.1 sh installer.sh; then exit 1; fi
    rm -f "$P/opkg" "$P/result"
done
echo 'INSTALLER TESTS PASSED'
