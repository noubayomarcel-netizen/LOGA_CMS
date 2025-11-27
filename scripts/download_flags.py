"""
LOGA CMS - Bulk Flag Downloader
Downloads all ISO 3166-1 alpha-2 country flags into static/flags/.
Uses the Hampus Borgos country-flags repo (PNG format).
"""

import os
import requests

# ISO 3166-1 alpha-2 codes (shortened here for clarity, expand as needed)
ISO_CODES = [
    "af","al","dz","as","ad","ao","ar","am","au","at","az","bs","bh","bd","bb","be","bz","bj","bt","bo","ba","bw","br","bn","bg","bf","bi","kh","cm","ca","cl","cn","co","cr","hr","cu","cy","cz","dk","do","ec","eg","sv","ee","et","fi","fr","ga","gm","ge","de","gh","gr","gt","gn","gy","ht","hn","hk","hu","is","in","id","ir","iq","ie","il","it","jm","jp","jo","kz","ke","kr","kw","lv","lb","ls","lr","lt","lu","mg","mw","my","ml","mt","mx","md","mc","mn","ma","mz","na","np","nl","nz","ng","no","pk","pa","py","pe","ph","pl","pt","qa","ro","ru","rw","sa","sn","rs","sg","sk","si","za","es","se","ch","tz","th","tr","ug","ua","ae","gb","us","uy","uz","ve","vn","zm","zw"
]

# Base URL for flags (Hampus Borgos repo)
BASE_URL = "https://raw.githubusercontent.com/hampusborgos/country-flags/main/png/"

# Destination folder
DEST_FOLDER = os.path.join("static", "flags")
os.makedirs(DEST_FOLDER, exist_ok=True)

def download_flag(code):
    url = f"{BASE_URL}{code}.png"
    dest_path = os.path.join(DEST_FOLDER, f"{code}.png")
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            with open(dest_path, "wb") as f:
                f.write(r.content)
            print(f"✅ Saved {code}.png")
        else:
            print(f"⚠️ Failed {code}: {r.status_code}")
    except Exception as e:
        print(f"❌ Error {code}: {e}")

def main():
    print("=== Downloading flags into static/flags/ ===")
    for code in ISO_CODES:
        download_flag(code)
    print("=== Done ===")

if __name__ == "__main__":
    main()
