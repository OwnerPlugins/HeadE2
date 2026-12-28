#!/bin/bash
# HeadE2 installer: wget -q --no-check-certificate "https://raw.githubusercontent.com/OwnerPlugins/HeadE2/main/installer.sh" -O - | /bin/sh

REPO='OwnerPlugins/HeadE2'
TMPPATH=/tmp/HeadE2-install
FILEPATH=/tmp/HeadE2-main.tar.gz

if [ -d /usr/lib64 ]; then
    PLUGINPATH=/usr/lib64/enigma2/python/Plugins/Extensions/HeadE2
else
    PLUGINPATH=/usr/lib/enigma2/python/Plugins/Extensions/HeadE2
fi

cleanup() {
    [ -d "$TMPPATH" ] && rm -rf "$TMPPATH"
    [ -f "$FILEPATH" ] && rm -f "$FILEPATH"
}

echo "Installing HeadE2..."
if ! { python3 --version || python --version; } 2>&1 | grep -q '^Python 3\.'; then
    echo "HeadE2 needs a Python 3 image (OpenATV 7.x / 8.x, OpenPLi, EGAMI)."
    exit 1
fi

cleanup
mkdir -p "$TMPPATH"
wget --no-check-certificate "https://github.com/$REPO/archive/refs/heads/main.tar.gz" -O "$FILEPATH" || { echo "Download failed!"; cleanup; exit 1; }
tar -xzf "$FILEPATH" -C "$TMPPATH" || { echo "Extraction failed!"; cleanup; exit 1; }

SOURCE=$(find "$TMPPATH" -type d -path "*/Plugins/Extensions/HeadE2" | head -n 1)
if [ -z "$SOURCE" ]; then
    echo "Plugin files not found in the archive!"
    cleanup
    exit 1
fi
version=$(sed -n 's/^__version__ = "\([^"]*\)".*/\1/p' "$SOURCE/__init__.py")

rm -rf "$PLUGINPATH"
mkdir -p "$PLUGINPATH"
cp -r "$SOURCE"/* "$PLUGINPATH/"
# Repository tools are not needed on the box: only the compiled .mo catalogues are used.
rm -f "$PLUGINPATH/update_translations.py" "$PLUGINPATH/translation_cache.json" "$PLUGINPATH/README.md"
find "$PLUGINPATH/locale" \( -name "*.po" -o -name "*.pot" \) -delete 2>/dev/null
sync
cleanup

echo "*****************************************"
echo "     HeadE2 $version installed"
echo "*              By Lululla               *"
echo "*****************************************"
echo "*   Restart the GUI to activate HeadE2  *"
echo "*****************************************"
exit 0
