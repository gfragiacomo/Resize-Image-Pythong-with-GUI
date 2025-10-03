#!/usr/bin/env python3
"""
Test script to verify metadata preservation
"""
import sys
import os
sys.path.insert(0, 'src')

from resizer.metadata import get_metadata_summary

def test_metadata(image_path):
    """Test metadata reading"""
    if not os.path.exists(image_path):
        print(f"Error: File not found: {image_path}")
        return
    
    print(f"\n📸 Analyzing metadata for: {os.path.basename(image_path)}")
    print("=" * 60)
    
    summary = get_metadata_summary(image_path)
    
    print(f"✓ EXIF:  {'Yes' if summary['has_exif'] else 'No'} ({summary['exif_count']} tags)")
    print(f"✓ IPTC:  {'Yes' if summary['has_iptc'] else 'No'} ({summary['iptc_count']} tags)")
    print(f"✓ XMP:   {'Yes' if summary['has_xmp'] else 'No'} ({summary['xmp_count']} tags)")
    
    if summary['has_iptc']:
        print("\n📝 IPTC contains: keywords, captions, location, copyright, etc.")
    if summary['has_xmp']:
        print("📝 XMP contains: ratings, labels, advanced metadata, etc.")
    
    print("\n" + "=" * 60)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        test_metadata(sys.argv[1])
    else:
        print("Usage: python test_metadata.py <image_path>")
        print("\nExample:")
        print("  python test_metadata.py /path/to/original.jpg")
        print("  python test_metadata.py /path/to/resized.jpg")
