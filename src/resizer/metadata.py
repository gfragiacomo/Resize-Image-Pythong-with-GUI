"""
Metadata preservation using pyexiv2 for complete EXIF, IPTC, and XMP support
"""
import os
import shutil
from typing import Optional


def copy_all_metadata(source_path: str, dest_path: str) -> bool:
    """
    Copy all metadata (EXIF, IPTC, XMP) from source to destination image.
    
    Args:
        source_path: Path to source image with metadata
        dest_path: Path to destination image (must exist)
    
    Returns:
        True if successful, False if pyexiv2 not available or error occurred
    """
    try:
        import pyexiv2
        
        # Read all metadata from source
        src_img = pyexiv2.Image(source_path)
        exif_data = src_img.read_exif()
        iptc_data = src_img.read_iptc()
        xmp_data = src_img.read_xmp()
        src_img.close()
        
        # Write all metadata to destination
        dest_img = pyexiv2.Image(dest_path)
        
        if exif_data:
            dest_img.modify_exif(exif_data)
        
        if iptc_data:
            dest_img.modify_iptc(iptc_data)
        
        if xmp_data:
            dest_img.modify_xmp(xmp_data)
        
        dest_img.close()
        return True
        
    except ImportError:
        # pyexiv2 not installed - fall back to no metadata copy
        return False
    except Exception as e:
        # Log error but don't fail the whole operation
        print(f"Warning: Could not copy metadata: {e}")
        return False


def get_metadata_summary(image_path: str) -> dict:
    """
    Get a summary of available metadata types in an image.
    
    Returns:
        Dict with keys: 'has_exif', 'has_iptc', 'has_xmp', 'exif_count', 'iptc_count', 'xmp_count'
    """
    try:
        import pyexiv2
        
        img = pyexiv2.Image(image_path)
        exif_data = img.read_exif()
        iptc_data = img.read_iptc()
        xmp_data = img.read_xmp()
        img.close()
        
        return {
            'has_exif': bool(exif_data),
            'has_iptc': bool(iptc_data),
            'has_xmp': bool(xmp_data),
            'exif_count': len(exif_data) if exif_data else 0,
            'iptc_count': len(iptc_data) if iptc_data else 0,
            'xmp_count': len(xmp_data) if xmp_data else 0,
        }
    except:
        return {
            'has_exif': False,
            'has_iptc': False,
            'has_xmp': False,
            'exif_count': 0,
            'iptc_count': 0,
            'xmp_count': 0,
        }
