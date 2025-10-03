from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from PIL import Image, ImageCms
import os

@dataclass
class ProfileConfig:
    target: str  # 'original' | 'srgb' | 'adobe-rgb'
    adobe_icc_path: Optional[str] = None  # path to AdobeRGB1998 ICC if available

_SUPPORTED_TARGETS = {"original", "srgb", "adobe-rgb"}


def load_adobe_profile(adobe_icc_path: Optional[str]):
    if not adobe_icc_path:
        return None
    if not os.path.isfile(adobe_icc_path):
        return None
    try:
        return ImageCms.getOpenProfile(adobe_icc_path)
    except Exception:
        return None


def convert_image_color_profile(img: Image.Image, cfg: ProfileConfig) -> Image.Image:
    if cfg.target not in _SUPPORTED_TARGETS:
        return img
    if cfg.target == 'original':
        return img

    # Source profile
    icc_bytes = img.info.get('icc_profile')
    if icc_bytes:
        try:
            src_profile = ImageCms.ImageCmsProfile(bytes(icc_bytes))
        except Exception:
            src_profile = ImageCms.createProfile('sRGB')
    else:
        src_profile = ImageCms.createProfile('sRGB')

    if cfg.target == 'srgb':
        dst_profile = ImageCms.createProfile('sRGB')
    else:  # adobe-rgb
        dst_profile = load_adobe_profile(cfg.adobe_icc_path)
        if dst_profile is None:
            # Fallback: keep as is
            return img

    try:
        # Ensure RGB mode for conversion pipeline simplicity
        if img.mode not in ('RGB', 'L'):
            working = img.convert('RGB')
        else:
            working = img
        converted = ImageCms.profileToProfile(working, src_profile, dst_profile, outputMode='RGB')
        return converted if converted is not None else img
    except Exception:
        return img
