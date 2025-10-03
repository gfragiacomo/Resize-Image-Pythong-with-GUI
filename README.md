# JPEG Batch Resizer

A **macOS-native** Python GUI tool to batch resize JPG/JPEG images while preserving folder hierarchy, choosing the target long side, JPEG quality, and color profile (Original, sRGB, Adobe RGB). Built with **PyQt5** for perfect macOS compatibility.

## ✨ Features
- 📁 Choose input root folder (all subfolders processed recursively)
- 📁 Choose output root folder (mirrors input hierarchy)
- 📏 Set target *long side* in pixels (short side auto-computed preserving aspect ratio)
- 🎚️ Set JPEG quality (1-100) with optimize + progressive encoding
- 🎨 Color profile handling:
  - `original`: leaves image/profile as-is
  - `srgb`: converts into sRGB
  - `adobe-rgb`: converts to Adobe RGB 1998 (requires ICC file)
- 📸 **Complete metadata preservation** (EXIF + IPTC + XMP)
  - Camera settings (ISO, aperture, shutter speed)
  - Keywords, captions, location names
  - Copyright, creator info, ratings
  - All Adobe Lightroom/Bridge metadata
- ⏭️ Skip already processed files
- 📊 Real-time progress bar and activity log
- 🧵 Responsive UI via background threading (no freezing!)
- 🎨 Beautiful native macOS interface (PyQt5)

## Requirements
```
Python 3.9+
Pillow >= 10.0.0
PyQt5 >= 5.15.9
pyexiv2 >= 2.15.0 (for complete metadata preservation)
colour-science >= 0.4.4 (for potential future advanced color conversions)

**System Requirements (macOS):**
- Homebrew (for exiv2 library)
- exiv2 library: `brew install exiv2`
```

## Installation
```bash
pip3 install -r requirements.txt
```

## Run
```bash
PYTHONPATH=src python3 src/main.py
```

Or simply:
```bash
python3 src/main.py
```
(from the project root)

## 🎨 Color Profiles & Adobe RGB
Pillow ships an sRGB profile internally. For Adobe RGB conversion:
1. Select "adobe-rgb" in the Color Profile dropdown
2. Click "Browse..." to select your `AdobeRGB1998.icc` file
3. Download ICC from [Adobe](https://www.adobe.com/support/downloads/iccprofiles/iccprofiles_win.html) if needed

## 📋 Metadata Preservation

The app uses **pyexiv2** to preserve **ALL** metadata types:

### ✅ What Gets Preserved:
- **EXIF**: Camera settings, date/time, ISO, aperture, shutter speed, focal length, GPS
- **IPTC**: Keywords, captions, headline, location (city/state/country), copyright, creator
- **XMP**: Adobe Lightroom/Bridge ratings, labels, hierarchical keywords, advanced metadata

### 🔍 Testing Metadata:
To verify metadata is preserved, use the included test script:
```bash
python test_metadata.py /path/to/original.jpg
python test_metadata.py /path/to/resized.jpg
```

### 📝 What This Means:
- ✅ Keywords added in Lightroom → **Preserved**
- ✅ Location names in Photos.app → **Preserved**
- ✅ Copyright and creator info → **Preserved**
- ✅ Star ratings → **Preserved**
- ✅ Color labels → **Preserved**
- ✅ GPS coordinates → **Preserved**

## 📦 Packaging as a macOS App Bundle

Create a standalone double-clickable `.app` using PyInstaller:

### Using PyInstaller (Recommended for PyQt5)
```bash
pip3 install pyinstaller
pyinstaller --noconfirm --windowed --onefile \
    --name "JPEG Batch Resizer" \
    --add-data "src/resizer:resizer" \
    src/main.py
```
The `.app` bundle will appear in `dist/JPEG Batch Resizer.app`.

### Using py2app
```bash
pip3 install py2app
```

Create a `setup.py`:
```python
from setuptools import setup

APP = ['src/main.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': False,
    'packages': ['PyQt5', 'PIL'],
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
```

Then build:
```bash
python3 setup.py py2app
```

The app appears in `dist/`.

## Tests
Run basic tests:
```
python -m unittest discover -s tests -p 'test_*.py'
```

## 🚀 Roadmap / Possible Enhancements
- ✅ ~~Explicit ICC file selection for Adobe RGB~~ (Done!)
- ✅ ~~Beautiful native macOS GUI~~ (Done with PyQt5!)
- ✅ ~~Real-time progress and logging~~ (Done!)
- Parallel processing (ThreadPool) with queue control
- Advanced color space conversions using `colour-science`
- Drag & drop folder support
- Settings persistence (remember last used values)
- Batch presets (save/load common configurations)
- Image format conversion (PNG→JPG, etc.)
- Logging to file

## License
MIT (add a LICENSE file if desired)
