#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ARCH="${1:-$(uname -m)}"
OUT="$ROOT/dist/macos-$ARCH"
APP="$OUT/Kaput.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
if [[ "$ARCH" == "universal" ]]; then
  rustup target add aarch64-apple-darwin x86_64-apple-darwin
  cargo build --release --manifest-path "$ROOT/native/rust/Cargo.toml" --target aarch64-apple-darwin
  cargo build --release --manifest-path "$ROOT/native/rust/Cargo.toml" --target x86_64-apple-darwin
  lipo -create "$ROOT/native/rust/target/aarch64-apple-darwin/release/kaput" "$ROOT/native/rust/target/x86_64-apple-darwin/release/kaput" -output "$APP/Contents/Resources/kaput-cli"
  xcrun swiftc -O -module-cache-path "$OUT/module-cache-arm64" -target arm64-apple-macosx13.0 "$ROOT/macos/App/KaputApp.swift" -framework SwiftUI -framework AppKit -o "$OUT/Kaput-arm64"
  xcrun swiftc -O -module-cache-path "$OUT/module-cache-x86_64" -target x86_64-apple-macosx13.0 "$ROOT/macos/App/KaputApp.swift" -framework SwiftUI -framework AppKit -o "$OUT/Kaput-x86_64"
  lipo -create "$OUT/Kaput-arm64" "$OUT/Kaput-x86_64" -output "$APP/Contents/MacOS/Kaput"
else
  case "$ARCH" in arm64|aarch64) TARGET=aarch64-apple-darwin; SWIFT_TARGET=arm64-apple-macosx13.0 ;; x86_64) TARGET=x86_64-apple-darwin; SWIFT_TARGET=x86_64-apple-macosx13.0 ;; *) echo "Use arm64, x86_64, or universal" >&2; exit 2 ;; esac
  cargo build --release --manifest-path "$ROOT/native/rust/Cargo.toml" --target "$TARGET"
  cp "$ROOT/native/rust/target/$TARGET/release/kaput" "$APP/Contents/Resources/kaput-cli"
  xcrun swiftc -O -module-cache-path "$OUT/module-cache" -target "$SWIFT_TARGET" "$ROOT/macos/App/KaputApp.swift" -framework SwiftUI -framework AppKit -o "$APP/Contents/MacOS/Kaput"
fi
chmod +x "$APP/Contents/MacOS/Kaput" "$APP/Contents/Resources/kaput-cli"
cp "$ROOT/macos/Info.plist" "$APP/Contents/Info.plist"
cat > "$OUT/Install Kaput.command" <<'INNER'
#!/bin/sh
APP="$(cd "$(dirname "$0")" && pwd)/Kaput.app"
mkdir -p "$HOME/Applications"
cp -R "$APP" "$HOME/Applications/Kaput.app"
open "$HOME/Applications/Kaput.app"
INNER
chmod +x "$OUT/Install Kaput.command"
cat > "$OUT/README.txt" <<'INNER'
KAPUT FOR macOS
Drag Kaput.app to Applications, or open Install Kaput.command.
On first launch, choose an optional default target.
Use only for authorized security research.
INNER
STAGE="$OUT/dmg-stage"
rm -rf "$STAGE"
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/Kaput.app"
ln -s /Applications "$STAGE/Applications"
cp "$OUT/README.txt" "$STAGE/README.txt"
if hdiutil create -volname "Kaput" -srcfolder "$STAGE" -ov -format UDZO "$OUT/Kaput-$ARCH.dmg"; then
  echo "Created DMG installer."
else
  echo "Disk image creation unavailable here; creating an app ZIP instead."
  ditto -c -k --sequesterRsrc --keepParent "$APP" "$OUT/Kaput-$ARCH.zip"
fi
rm -rf "$STAGE" "$OUT/module-cache" "$OUT/module-cache-arm64" "$OUT/module-cache-x86_64"
echo "Built $APP"
if [[ -f "$OUT/Kaput-$ARCH.dmg" ]]; then echo "Installer: $OUT/Kaput-$ARCH.dmg"; elif [[ -f "$OUT/Kaput-$ARCH.zip" ]]; then echo "Installer: $OUT/Kaput-$ARCH.zip"; fi
