import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import colors
from pathlib import Path
import sys

def get_grib_data(path, mode):
    with open(path, 'rb') as f:
        grib = json.load(f)
        if mode == 'pollution':
            grib_data = grib[0]['data']
        else:
            grib_data = grib[0]['data']

    return grib_data

def get_cmap(mode):    
    if mode == 'temperature':
        cmap = LinearSegmentedColormap.from_list('violet_temp', colors.temp_colors, N=512)
    elif mode == 'pollution':
        cmap = LinearSegmentedColormap.from_list('pollution_cmap', colors.pollution_colors, N=512)
    elif mode == 'precipitation':
        cmap = LinearSegmentedColormap.from_list('precip_cmap', colors.precip_colors, N=512)
    return cmap

def create_figure(grib_data, cmap, mode):
    # Convert to numpy array - pollution is already 2D, others need reshaping
    
    grib_array = np.array(grib_data).reshape(721, 1440)  # Reshape 1D to 2D
    
    # Apply logarithmic scaling for small values to make them visible
    if mode == 'precipitation':
        grib_array = np.log10(grib_array + 1e-10)  # Add small value to avoid log(0)
    elif mode == 'pollution':
        #grib_array = grib_array * 3600000000000
        grib_array = np.log10(grib_array)  # Add small value to avoid log(0)
    
    # Shift longitude so 0° is in center (roll by half the width)
    grib_array = np.roll(grib_array, 720, axis=1)
    
    plt.figure(figsize=(18, 9), dpi=150)
    plt.imshow(grib_array, cmap=cmap, aspect='equal', origin='upper', 
            extent=[-180, 180, -90, 90])
    plt.axis('off')
    plt.gca().set_position([0, 0, 1, 1])
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.savefig(f'earth_{mode}.png', dpi=150, bbox_inches='tight', 
            pad_inches=0, facecolor='black', edgecolor='none')

if __name__ == "__main__":
    MODE = sys.argv[1] if len(sys.argv) > 1 else 'temperature'
    
    json_path = Path(__file__).resolve().parent.parent / 'data' / f'{MODE}_data.json'
    grib_data = get_grib_data(json_path, MODE)
    cmap = get_cmap(MODE)
    create_figure(grib_data, cmap, MODE)

