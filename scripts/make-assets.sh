#!/usr/bin/env bash
# Makes the site's images from the app repo: icons, screenshots (WebP), the QR code and the link previews.
# Run it again when the app's icon or screenshots change, then commit public/assets/.
#
# Usage: scripts/make-assets.sh [path to the iTransCO app repo]   (default: ../iTransCO-27)
# Needs macOS (sips, swift) and cwebp (brew install webp).
set -euo pipefail

SITE="$(cd "$(dirname "$0")/.." && pwd)"
APP="$(cd "${1:-$SITE/../iTransCO-27}" && pwd)"
ASSETS="$SITE/public/assets"
ICON="$APP/iTransCO/Assets.xcassets/AppIcon.appiconset/AppIcon.png"
FONT="$APP/Packages/iTransKit/Sources/DesignSystem/Resources/Fonts/AtkinsonHyperlegibleNext-Bold.ttf"
# The app repo saves screenshots per device; the site uses the largest iPhone's, set SHOTS_DEVICE for another.
SHOTS="$APP/docs/app-store/screenshots/${SHOTS_DEVICE:-iphone-18-pro-max}"
SCREEN_WIDTH=640      # Screenshots show at up to 320 CSS px: twice that for sharp screens.
WEBP_QUALITY=82
ICON_SIZE=256         # Shown at up to 112 CSS px.
TOUCH_ICON_SIZE=180   # Apple's home screen icon size.
FAVICON_SIZE=32

command -v cwebp >/dev/null || { echo "cwebp is missing: brew install webp" >&2; exit 1; }
[[ -f "$ICON" ]] || { echo "No app icon at $ICON" >&2; exit 1; }
[[ -d "$SHOTS/en" ]] || { echo "No screenshots in $SHOTS: run the app repo's scripts/app-store-screenshots.sh" >&2; exit 1; }

mkdir -p "$ASSETS/screens"
sips -s format png -Z "$ICON_SIZE" "$ICON" --out "$ASSETS/icon.png" >/dev/null
sips -s format png -Z "$TOUCH_ICON_SIZE" "$ICON" --out "$SITE/public/apple-touch-icon.png" >/dev/null
sips -s format png -Z "$FAVICON_SIZE" "$ICON" --out "$ASSETS/favicon.png" >/dev/null
sips -s format ico -Z "$FAVICON_SIZE" "$ICON" --out "$SITE/public/favicon.ico" >/dev/null

for language in en es gl; do
  mkdir -p "$ASSETS/screens/$language"
  for shot in "$SHOTS/$language"/*.png; do
    name="$(basename "$shot" .png)"
    cwebp -quiet -q "$WEBP_QUALITY" -resize "$SCREEN_WIDTH" 0 "$shot" -o "$ASSETS/screens/$language/$name.webp"
  done
done

swift "$SITE/scripts/make-images.swift" "$ICON" "$FONT" "$ASSETS"
echo "Assets written to $ASSETS"
