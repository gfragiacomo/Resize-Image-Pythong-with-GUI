# 📦 Building macOS Application Bundle

## Quick Start - You Already Have the App!

Your app has been built and is ready to use:

📁 **Location**: `dist/JPEG Batch Resizer.app`

## How to Install & Use

### Option 1: Run from Current Location
Simply **double-click** on:
```
dist/JPEG Batch Resizer.app
```

### Option 2: Install to Applications Folder (Recommended)
1. Open Finder
2. Drag `dist/JPEG Batch Resizer.app` to your **Applications** folder
3. Double-click to launch from Applications

## First Time Running

macOS may show a security warning because the app isn't from the App Store:

### If you see "Cannot be opened because it is from an unidentified developer":

**Solution 1 - Quick Fix:**
1. Right-click (or Control-click) on the app
2. Select "Open"
3. Click "Open" in the dialog
4. Future launches will work normally

**Solution 2 - System Settings:**
1. Try to open the app (it will fail)
2. Go to **System Settings** → **Privacy & Security**
3. Scroll down to see "JPEG Batch Resizer was blocked"
4. Click **"Open Anyway"**
5. Confirm

**Solution 3 - Terminal Command:**
```bash
xattr -cr "/Applications/JPEG Batch Resizer.app"
```

## Building a New Version

If you make changes to the code, rebuild the app:

```bash
./build_app.sh
```

Or manually:
```bash
python3 -m PyInstaller \
    --name "JPEG Batch Resizer" \
    --windowed \
    --onedir \
    --clean \
    --noconfirm \
    --add-data "src/resizer:resizer" \
    --hidden-import "pyexiv2" \
    --osx-bundle-identifier "com.jpegbatchresizer.app" \
    src/main.py
```

## What's Inside the .app Bundle

The `.app` is actually a folder containing:
- **MacOS/**: Your executable
- **Resources/**: Python runtime, libraries, and dependencies
- **Frameworks/**: PyQt5 and other frameworks
- **Info.plist**: App metadata

To see inside:
```bash
ls -la "dist/JPEG Batch Resizer.app/Contents/"
```

## App Size & Performance

- **Size**: ~26 MB (includes Python runtime, PyQt5, Pillow, pyexiv2)
- **Startup**: 1-2 seconds on first launch
- **Performance**: Same as running from terminal
- **Memory**: Similar to Python script (~100-200 MB)

## Distributing to Others

If you want to share the app:

### Option A: Simple ZIP (for personal use)
```bash
cd dist
zip -r "JPEG Batch Resizer.zip" "JPEG Batch Resizer.app"
```

Send the ZIP file. Recipients need to:
1. Unzip
2. Right-click → Open (first time only)

### Option B: Code Signing (for wider distribution)
Requires Apple Developer account ($99/year):
```bash
codesign --deep --force --sign "Developer ID Application: Your Name" \
    "dist/JPEG Batch Resizer.app"
```

### Option C: Notarization (for public distribution)
After signing, notarize with Apple:
```bash
xcrun notarytool submit "JPEG Batch Resizer.app.zip" \
    --apple-id "your@email.com" \
    --password "app-specific-password" \
    --team-id "TEAMID"
```

## Troubleshooting

### "Python not found" error:
The app is self-contained and doesn't need Python installed. This shouldn't happen.

### "pyexiv2 library not found":
The build includes pyexiv2, but you might need to include the exiv2 library:
```bash
# Add to PyInstaller command:
--hidden-import-paths=/opt/homebrew/lib
```

### App is too large:
- The app includes the full Python runtime
- Use `--onefile` for a single executable (but slower startup)
- Current `--onedir` mode is recommended for best performance

### "Could not resolve libexiv2.28.dylib" warning:
This warning is usually harmless. The library is included and works fine.
If issues occur, copy the library manually:
```bash
cp /opt/homebrew/lib/libexiv2.28.dylib \
   "dist/JPEG Batch Resizer.app/Contents/Frameworks/"
```

## Updating the App

1. Make changes to `src/main.py` or other source files
2. Run `./build_app.sh`
3. Replace the old app with the new one in Applications

## Uninstalling

Simply drag the app to Trash:
```bash
rm -rf "/Applications/JPEG Batch Resizer.app"
```

---

## Quick Reference

| Action | Command |
|--------|---------|
| **Build App** | `./build_app.sh` |
| **Run App** | Double-click `JPEG Batch Resizer.app` |
| **Install** | Drag to `/Applications/` |
| **Allow Opening** | Right-click → Open |
| **Remove Security Flags** | `xattr -cr "path/to/app"` |
| **Check Contents** | `ls "app.app/Contents/"` |
| **Create ZIP** | `zip -r app.zip app.app` |

---

**Your app is ready to use! 🎉**

Just double-click `dist/JPEG Batch Resizer.app` and enjoy!
