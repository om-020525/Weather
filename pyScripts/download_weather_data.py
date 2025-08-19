import requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

def download_data(date_str, cycle, mode):
    if mode == 'all':
        base_url = "https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod"
        url = f"{base_url}/gfs.{date_str}/{cycle}/atmos/gfs.t{cycle}z.pgrb2.0p25.f000"
    elif mode == 'temperature':
        base_url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
        url = f"{base_url}?dir=%2Fgfs.{date_str}%2F{cycle}%2Fatmos&file=gfs.t{cycle}z.pgrb2.0p25.f000&var_TMP=on&lev_2_m_above_ground=on"
    elif mode == 'precipitation':
        base_url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
        url = f"{base_url}?dir=%2Fgfs.{date_str}%2F{cycle}%2Fatmos&file=gfs.t{cycle}z.pgrb2.0p25.f000&var_PRATE=on&lev_surface=on"
    elif mode == 'pollution':
        base_url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gefs_chem_0p25.pl"
        url = f"{base_url}?file=gefs.chem.t{cycle}z.a2d_0p25.f000.grib2&lev_surface=on&var_PMTC=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90&dir=%2Fgefs.{date_str}%2F{cycle}%2Fchem%2Fpgrb2ap25"

    print(f"🔍 Trying {date_str} {cycle}Z {mode}...")    
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200 and len(response.content) > 100000:
            grib2_path = Path(__file__).resolve().parent.parent / 'data' / f'global_{mode}.grib2'
            with open(grib2_path, 'wb') as f:
                f.write(response.content)     
            print(f"✅ Downloaded: {len(response.content):,} bytes from {date_str} {cycle}Z")
            print(f"✅ Saved as global_{mode}.grib2")
            return True
        else:
            print(f"   ❌ Unavailable {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

# Get current time and find latest GFS run
now = datetime.now(timezone.utc)
# Try recent GFS cycles (every 6 hours: 00, 06, 12, 18 UTC)
for mode in ['temperature', 'precipitation', 'pollution']:
    success = False
    for days_back in range(3):
        if success:
            break
        date = now - timedelta(days=days_back)
        date_str = date.strftime('%Y%m%d')
        for cycle in ['18', '12', '06', '00']:
            if success:
                break
            success = download_data(date_str, cycle, mode)         
    if not success:
        print(f"❌ No available {mode} data found")
print("✅ All data downloaded successfully")