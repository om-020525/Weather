#!/usr/bin/env python3

import subprocess
import sys
import json
from pathlib import Path

def convert_with_cfgrib(grib_path, json_path):
    """Fallback conversion using cfgrib with clean output"""
    try:
        import xarray as xr
        
        ds = xr.open_dataset(grib_path, engine='cfgrib')
        
        # Create clean structure similar to weacast output
        messages = []
        for var_name, var_data in ds.data_vars.items():
            header = dict(var_data.attrs)
            header.update(dict(ds.attrs))
            
            # Use existing GRIB parameters with proper names
            grib_attrs = dict(var_data.attrs)
            header.update({
                "nx": grib_attrs.get("GRIB_Ni"),
                "ny": grib_attrs.get("GRIB_Nj"),
                "basicAngle": 0,
                "lo1": grib_attrs.get("GRIB_longitudeOfFirstGridPointInDegrees"),
                "la1": grib_attrs.get("GRIB_latitudeOfFirstGridPointInDegrees"),
                "lo2": grib_attrs.get("GRIB_longitudeOfLastGridPointInDegrees"),
                "la2": grib_attrs.get("GRIB_latitudeOfLastGridPointInDegrees"),
                "dx": grib_attrs.get("GRIB_iDirectionIncrementInDegrees"),
                "dy": grib_attrs.get("GRIB_jDirectionIncrementInDegrees")
            })
            
            # Flatten to 1D array to match Java tool format
            data_flat = var_data.values.flatten().tolist()
            
            message = {
                'header': header,
                'data': data_flat
            }
            messages.append(message)
        
        with open(json_path, 'w') as f:
            json.dump(messages, f, indent=4)
        
        ds.close()
        
        file_size = json_path.stat().st_size
        print(f"✅ cfgrib conversion complete!")
        print(f"   📊 Size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
        return True
        
    except Exception as e:
        print(f"❌ cfgrib fallback failed: {e}")
        return False

def convert_grib2_to_json(mode='temperature'):
    # Paths
    data_dir = Path(__file__).resolve().parent.parent / 'data'
    grib_path = data_dir / f'global_{mode}.grib2'
    json_path = data_dir / f'{mode}_data.json'
    
    if not grib_path.exists():
        print(f"❌ GRIB2 file not found: {grib_path}")
        return False
    
    # Java command
    jar_path = r"C:\Users\oshitole\AppData\Roaming\npm\node_modules\weacast-grib2json\bin\grib2json.jar"
    
    cmd = [
        'java', '-jar', jar_path,
        '--names', '--data',
        '--output', str(json_path),
        str(grib_path)
    ]
    
    print(f"🔄 Converting {grib_path.name} to JSON...")
    print(f"📁 Output: {json_path}")
    print(f"⚡ Command: {' '.join(cmd)}")
    
    try:
        # Run the conversion without check=True to handle errors manually
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and json_path.exists():
            file_size = json_path.stat().st_size
            print(f"✅ Conversion complete!")
            print(f"   📊 Size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
            return True
        else:
            # Java tool failed, try cfgrib fallback
            print(f"⚠️ Java tool failed, trying cfgrib fallback...")
            return convert_with_cfgrib(grib_path, json_path)
            
    except FileNotFoundError:
        print(f"❌ Java not found, trying cfgrib fallback...")
        return convert_with_cfgrib(grib_path, json_path)
    except Exception as e:
        print(f"❌ Java tool error, trying cfgrib fallback...")
        return convert_with_cfgrib(grib_path, json_path)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else 'temperature'
    
    valid_modes = ['temperature', 'precipitation', 'pollution']
    if mode not in valid_modes:
        print(f"❌ Invalid mode. Choose from: {valid_modes}")
        sys.exit(1)
    
    success = convert_grib2_to_json(mode)
    sys.exit(0 if success else 1)
