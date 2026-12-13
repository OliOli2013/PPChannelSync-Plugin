#!/bin/sh
set -eu
BASE="https://raw.githubusercontent.com/OliOli2013/PPChannelSync-Plugin/main"
DIR="$(mktemp -d /tmp/ppchannelsync.XXXXXX)"
trap 'rm -rf "$DIR"' EXIT
trap 'exit 1' INT TERM HUP
if command -v opkg >/dev/null 2>&1; then
    EXT=ipk
    KEY=sha256
elif command -v dpkg >/dev/null 2>&1; then
    EXT=deb
    KEY=deb_sha256
else
    echo "Nie znaleziono opkg ani dpkg." >&2
    exit 1
fi
command -v sha256sum >/dev/null 2>&1 || { echo "Brak sha256sum." >&2; exit 1; }
fetch_file() {
    if command -v curl >/dev/null 2>&1; then
        curl -q --fail --proto '=https' --proto-redir '=https' -LsS --max-time 90 -o "$2" "$1"
    else
        wget -q -O "$2" "$1"
    fi
}
fetch_file "$BASE/update.json" "$DIR/update.json"
field() {
    sed -n 's/^[[:space:]]*"'"$1"'"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$DIR/update.json"
}
URL="$(field "$EXT"_url)"
SHA="$(field "$KEY")"
VERSION="$(field version)"
case "$VERSION" in ''|*[!0-9a-z.+~-]*) exit 1 ;; esac
[ "$URL" = "$BASE/packages/enigma2-plugin-extensions-ppchannelsync_""$VERSION""_all.$EXT" ] || exit 1
echo "$SHA" | grep -Eq '^[0-9a-f]{64}$' || { echo "Brak prawidłowej sumy SHA-256." >&2; exit 1; }
FILE="$DIR/ppchannelsync.$EXT"
fetch_file "$URL" "$FILE"
[ -s "$FILE" ] && [ "$(sha256sum "$FILE" | cut -d ' ' -f1)" = "$SHA" ] || {
    echo "Błąd weryfikacji SHA-256 pakietu. Instalacja przerwana." >&2
    exit 1
}
if [ "$EXT" = ipk ]; then
    opkg install --force-reinstall "$FILE"
else
    dpkg -i "$FILE"
fi
echo "Zainstalowano PP Channel Sync $VERSION. Wykonaj restart GUI Enigma2."
