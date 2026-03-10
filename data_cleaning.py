import pandas as pd
import os
import glob

RAW_DIR = "data/raw"
CLEAN_DIR = "data/cleaned"

os.makedirs(CLEAN_DIR, exist_ok=True)

# Columns relevant for football analytics
CORE_COLUMNS = [
    "Date","HomeTeam","AwayTeam","Referee",
    "FTHG","FTAG","FTR",
    "HTHG","HTAG","HTR",
    "HS","AS",
    "HST","AST",
    "HF","AF",
    "HC","AC",
    "HY","AY",
    "HR","AR"
]

TEAM_RENAME_MAP = {

    "Man United": "Manchester United",
    "Man Utd": "Manchester United",
    "Manchester Utd": "Manchester United",
    "Man City": "Manchester City",

    "Spurs": "Tottenham",
    "Tottenham Hotspur": "Tottenham",

    "Wolves": "Wolverhampton",
    "Wolverhampton Wanderers": "Wolverhampton",

    "West Brom": "West Bromwich Albion",
    "West Bromwich": "West Bromwich Albion",

    "Sheff Utd": "Sheffield United",
    "Sheffield Utd": "Sheffield United",

    "Sheff Wed": "Sheffield Wednesday",

    "Nott'm Forest": "Nottingham Forest",
    "Nottm Forest": "Nottingham Forest",

    "Newcastle Utd": "Newcastle United",

    "Leicester": "Leicester City",

    "Leeds": "Leeds United",

    "Brighton": "Brighton and Hove Albion",
    "Brighton & Hove Albion": "Brighton and Hove Albion",

    "Hull": "Hull City",
    "Birmingham": "Birmingham City",
    "Cardiff": "Cardiff City",
    "Swansea": "Swansea City",
    "Stoke": "Stoke City",
    "Norwich": "Norwich City",
    "Ipswich": "Ipswich Town",
    "Bolton": "Bolton Wanderers",
    "Blackburn": "Blackburn Rovers",
    "West Ham": "West Ham United",
    "QPR": "Queens Park Rangers",

    "Wigan": "Wigan Athletic",
    "Charlton": "Charlton Athletic",
    "Huddersfield": "Huddersfield Town",
    "Luton": "Luton Town",
    "Derby": "Derby County",

    "Reading": "Reading",
    "Watford": "Watford",
    "Fulham": "Fulham",
    "Arsenal": "Arsenal",
    "Chelsea": "Chelsea",
    "Liverpool": "Liverpool",
    "Everton": "Everton",
    "Crystal Palace": "Crystal Palace",
    "Aston Villa": "Aston Villa",
    "Southampton": "Southampton",
    "Burnley": "Burnley",
    "Bournemouth": "Bournemouth",
    "Brentford": "Brentford"
}


files = glob.glob(f"{RAW_DIR}/*.csv")


def clean_dataframe(df, season):

    # Remove unnamed columns
    df = df.loc[:, ~df.columns.str.contains("^Unnamed")]

    # Remove duplicate columns
    df = df.loc[:, ~df.columns.duplicated()]

    # Keep only relevant columns
    df = df[[col for col in CORE_COLUMNS if col in df.columns]]

    # Rename columns
    df = df.rename(columns={
        "Date":"match_date",
        "HomeTeam":"home_team",
        "AwayTeam":"away_team",
        "Referee":"referee",
        "FTHG":"home_goals",
        "FTAG":"away_goals",
        "FTR":"result",
        "HTHG":"home_goals_ht",
        "HTAG":"away_goals_ht",
        "HTR":"result_ht",
        "HS":"home_shots",
        "AS":"away_shots",
        "HST":"home_shots_target",
        "AST":"away_shots_target",
        "HF":"home_fouls",
        "AF":"away_fouls",
        "HC":"home_corners",
        "AC":"away_corners",
        "HY":"home_yellow",
        "AY":"away_yellow",
        "HR":"home_red",
        "AR":"away_red"
    })

    # Add season
    df["season"] = season

    # Convert date
    if "match_date" in df.columns:
        df["match_date"] = pd.to_datetime(
            df["match_date"],
            dayfirst=True,
            errors="coerce"
        )

    # Numeric columns
    numeric_cols = [
        "home_goals","away_goals",
        "home_goals_ht","away_goals_ht",
        "home_shots","away_shots",
        "home_shots_target","away_shots_target",
        "home_fouls","away_fouls",
        "home_corners","away_corners",
        "home_yellow","away_yellow",
        "home_red","away_red"
    ]

    # Convert numeric
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill NaN only for existing columns
    existing_numeric_cols = [col for col in numeric_cols if col in df.columns]
    df[existing_numeric_cols] = df[existing_numeric_cols].fillna(0)

    # Fill referee
    if "referee" in df.columns:
        df["referee"] = df["referee"].fillna("Unknown")

    # Drop rows without teams
    df = df.dropna(subset=["home_team","away_team"])

    # Normalize team names
    df["home_team"] = df["home_team"].replace(TEAM_RENAME_MAP)
    df["away_team"] = df["away_team"].replace(TEAM_RENAME_MAP)

    df["home_team"] = df["home_team"].str.strip()
    df["away_team"] = df["away_team"].str.strip()

    # Remove duplicates
    df = df.drop_duplicates(
        subset=["match_date","home_team","away_team"]
    )

    # Sanity checks
    for col in ["home_goals","away_goals","home_shots","away_shots"]:
        if col in df.columns:
            df[col] = df[col].clip(lower=0)

    # Sort
    if "match_date" in df.columns:
        df = df.sort_values("match_date")

    df = df.reset_index(drop=True)

    return df


for file in files:

    season = os.path.basename(file).replace(".csv","")

    print(f"Cleaning season {season}")

    try:
        df = pd.read_csv(
            file,
            encoding="latin1",
            engine="python",
            on_bad_lines="skip"
        )
    except Exception as e:
        print(f"Skipping {file} due to error: {e}")
        continue

    df.columns = df.columns.str.strip()

    df_clean = clean_dataframe(df, season)

    output_path = f"{CLEAN_DIR}/{season}.csv"

    df_clean.to_csv(output_path, index=False)

    print(f"Saved → {output_path}")