#!/usr/bin/env python3

import sys
from PIL import Image
from pathlib import Path

def combine_images(mode='pollution'):
    # Paths
    base_image_path = Path(__file__).resolve().parent.parent / 'assets' / 'earth_vegetation.jpg'
    overlay_image_path = Path(__file__).resolve().parent.parent / 'assets' / f'earth_{mode}.png'
    output_path = Path(__file__).resolve().parent.parent / f'{mode}_combined.png'
    
    # Load base image (earth atmosphere)
    base = Image.open(base_image_path)
    
    # Load overlay image (pollution/temperature/precipitation)
    overlay = Image.open(overlay_image_path)
    
    # Resize overlay to match base image dimensions
    overlay = overlay.resize(base.size, Image.Resampling.LANCZOS)
    
    # Convert to RGBA for transparency support
    base = base.convert('RGBA')
    overlay = overlay.convert('RGBA')
    
    # Make overlay very subtle (98% transparent)
    overlay_alpha = overlay.split()[3]  # Get alpha channel
    overlay_alpha = overlay_alpha.point(lambda p: int(p * 0.3))  # 2% visibility
    overlay.putalpha(overlay_alpha)
    
    # Combine images
    combined = Image.alpha_composite(base, overlay)
    
    # Save combined image
    combined.save(output_path, 'PNG')
    
    print(f"Combined image saved: {output_path}")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else 'pollution'
    combine_images(mode)
