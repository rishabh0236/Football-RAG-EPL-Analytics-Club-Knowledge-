import pandas as pd
import glob
import os

os.makedirs("data/processed", exist_ok=True)

files = glob.glob("data/raw/epl_*.csv")

dfs = []

for file in files:
    print(f"Reading {file}")

    try:
        df = pd.read_csv(
            file,
            encoding="latin1",
            on_bad_lines="skip"
        )

        season = file.split("_")[-1].replace(".csv", "")
        df["season"] = season

        dfs.append(df)

    except Exception as e:
        print(f"Error reading {file}: {e}")

full_df = pd.concat(dfs, ignore_index=True)

print("Total matches:", len(full_df))

full_df.to_csv("data/processed/epl_full_dataset.csv", index=False)

print("Saved merged dataset.")