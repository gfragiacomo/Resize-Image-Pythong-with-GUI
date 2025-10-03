#!/bin/bash
# Build script to create macOS .app bundle

echo "🔨 Building JPEG Batch Resizer.app..."
echo ""

# Clean previous builds
rm -rf build dist

# Build the app with PyInstaller (using python3 -m to ensure correct path)
python3 -m PyInstaller \
    --name "JPEG Batch Resizer" \
    --windowed \
    --onedir \
    --clean \
    --noconfirm \
    --add-data "src/resizer:resizer" \
    --hidden-import "pyexiv2" \
    --hidden-import "PIL" \
    --osx-bundle-identifier "com.jpegbatchresizer.app" \
    src/main.py

# Check if build was successful
if [ -d "dist/JPEG Batch Resizer.app" ]; then
    echo ""
    echo "✅ Build successful!"
    echo ""
    echo "📦 Your app is ready at:"
    echo "   dist/JPEG Batch Resizer.app"
    echo ""
    echo "📋 To install:"
    echo "   1. Drag 'JPEG Batch Resizer.app' to your Applications folder"
    echo "   2. Double-click to run!"
    echo ""
    echo "💡 First time running:"
    echo "   macOS may ask for permission to run the app."
    echo "   Go to System Settings → Privacy & Security if needed."
    echo ""
else
    echo ""
    echo "❌ Build failed. Check the output above for errors."
    echo ""
fi
