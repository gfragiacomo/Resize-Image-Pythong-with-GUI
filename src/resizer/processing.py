from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional, Tuple
from PIL import Image
from .color_profiles import ProfileConfig, convert_image_color_profile
from .metadata import copy_all_metadata

SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.JPG', '.JPEG'}

@dataclass
class ResizeOptions:
    long_side: int  # pixels for the longer dimension
    quality: int  # JPEG quality 1-100
    color_profile: str  # 'original' | 'srgb' | 'adobe-rgb'
    keep_metadata: bool = True
    adobe_icc_path: Optional[str] = None  # optional path to AdobeRGB1998.icc


def calculate_new_size(width: int, height: int, target_long_side: int) -> Tuple[int, int]:
    if target_long_side <= 0:
        raise ValueError("target_long_side must be > 0")
    if width >= height:
        scale = target_long_side / float(width)
    else:
        scale = target_long_side / float(height)
    new_w = max(1, int(round(width * scale)))
    new_h = max(1, int(round(height * scale)))
    return new_w, new_h


def resize_image(input_path: str, output_path: str, options: ResizeOptions) -> None:
    with Image.open(input_path) as im:
        original_mode = im.mode
        width, height = im.size
        new_size = calculate_new_size(width, height, options.long_side)
        if new_size != im.size:
            im = im.resize(new_size, Image.Resampling.LANCZOS)
        # Color profile conversion via dedicated module
        im = convert_image_color_profile(im, ProfileConfig(target=options.color_profile, adobe_icc_path=options.adobe_icc_path))
        save_kwargs = {
            'format': 'JPEG',
            'quality': max(1, min(options.quality, 100)),
            'optimize': True,
            'progressive': True
        }
        icc = im.info.get('icc_profile')
        if icc:
            save_kwargs['icc_profile'] = icc
        
        # Basic EXIF preservation via Pillow (fast, lightweight)
        if options.keep_metadata:
            exif = im.info.get('exif')
            if exif:
                save_kwargs['exif'] = exif
        
        # Ensure RGB
        if im.mode not in ('RGB', 'L'):
            im = im.convert('RGB')
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        im.save(output_path, **save_kwargs)
    
    # After saving, copy ALL metadata (EXIF, IPTC, XMP) using pyexiv2
    # This preserves keywords, location, copyright, ratings, etc.
    if options.keep_metadata:
        copy_all_metadata(input_path, output_path)


def is_image_file(path: str) -> bool:
    return os.path.splitext(path)[1] in SUPPORTED_EXTENSIONS
