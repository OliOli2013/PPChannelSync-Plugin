#!/bin/sh
set -eu
BASE="https://raw.githubusercontent.com/OliOli2013/PPChannelSync-Plugin/main"
PACKAGE=enigma2-plugin-extensions-ppchannelsync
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
    elif command -v python3 >/dev/null 2>&1; then
        python3 - "$1" "$2" <<'PYTHON'
import ssl
import sys
from urllib.request import urlopen
with urlopen(sys.argv[1], context=ssl.create_default_context(), timeout=90) as response:
    if response.geturl() != sys.argv[1]:
        raise ValueError("Unexpected redirect")
    data = response.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise ValueError("File too large")
    with open(sys.argv[2], "wb") as target:
        target.write(data)
PYTHON
    else
        wget --max-redirect=0 -q -O "$2" "$1"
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
[ "$URL" = "$BASE/packages/${PACKAGE}_${VERSION}_all.$EXT" ] || exit 1
echo "$SHA" | grep -Eq '^[0-9a-f]{64}$' || { echo "Brak prawidłowej sumy SHA-256." >&2; exit 1; }
FILE="$DIR/ppchannelsync.$EXT"
fetch_file "$URL" "$FILE"
[ -s "$FILE" ] && [ "$(sha256sum "$FILE" | cut -d ' ' -f1)" = "$SHA" ] || {
    echo "Błąd weryfikacji SHA-256 pakietu. Instalacja przerwana." >&2
    exit 1
}
if [ "$EXT" = ipk ]; then
    # opkg 0.6.3 refuses a local file matching the installed version.
    CURRENT="$(opkg status "$PACKAGE" 2>/dev/null || true)"
    if [ "$(printf '%s\n' "$CURRENT" | sed -n 's/^Version:[[:space:]]*//p')" = "$VERSION" ]; then
        opkg --force-reinstall install "$FILE"
    else
        opkg install "$FILE"
    fi
    STATUS="$(opkg status "$PACKAGE")"
else
    dpkg -i "$FILE"
    STATUS="$(dpkg -s "$PACKAGE")"
fi
if ! printf '%s\n' "$STATUS" | grep -Eq '^Status:[[:space:]]+install[[:space:]]+(user|ok)[[:space:]]+installed[[:space:]]*$' ||
   [ "$(printf '%s\n' "$STATUS" | sed -n 's/^Version:[[:space:]]*//p')" != "$VERSION" ]; then
    echo "Nie potwierdzono instalacji PP Channel Sync $VERSION." >&2
    exit 1
fi
echo "Zainstalowano PP Channel Sync $VERSION. Wykonaj restart GUI Enigma2."
