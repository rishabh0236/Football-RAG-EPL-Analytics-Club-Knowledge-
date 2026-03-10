import requests
import os
from tqdm import tqdm

# Create directories
os.makedirs("data/raw", exist_ok=True)

# Last ~25 seasons
seasons = [
"2324","2223","2122","2021","1920",
"1819","1718","1617","1516","1415",
"1314","1213","1112","1011","0910",
"0809","0708","0607","0506","0405",
"0304","0203","0102","0001","9900"
]

base_url = "https://www.football-data.co.uk/mmz4281"

for season in tqdm(seasons):

    url = f"{base_url}/{season}/E0.csv"
    output_path = f"data/raw/epl_{season}.csv"

    try:
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
        else:
            print(f"Failed to download {season}")

    except Exception as e:
        print(f"Error downloading {season}: {e}")

print("Download complete.")