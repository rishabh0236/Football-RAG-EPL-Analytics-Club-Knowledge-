import pandas as pd
import glob
import os
from sqlalchemy import create_engine, text

# -----------------------------
# DATABASE CONFIG
# -----------------------------

DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "epl_db"

DATA_DIR = "data/cleaned"

# -----------------------------
# CONNECT DATABASE
# -----------------------------

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

print("Connected to PostgreSQL")

# -----------------------------
# CREATE TABLES
# -----------------------------

create_tables_sql = """

CREATE TABLE IF NOT EXISTS teams (
    team_id SERIAL PRIMARY KEY,
    team_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS seasons (
    season_id SERIAL PRIMARY KEY,
    season_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS matches (

    match_id SERIAL PRIMARY KEY,

    season_id INT REFERENCES seasons(season_id),

    match_date DATE,

    home_team_id INT REFERENCES teams(team_id),
    away_team_id INT REFERENCES teams(team_id),

    home_goals INT,
    away_goals INT,

    home_shots INT,
    away_shots INT,

    home_shots_target INT,
    away_shots_target INT,

    home_fouls INT,
    away_fouls INT,

    home_corners INT,
    away_corners INT,

    home_yellow INT,
    away_yellow INT,

    home_red INT,
    away_red INT
);
"""

with engine.connect() as conn:
    conn.execute(text(create_tables_sql))
    conn.commit()

print("Tables created successfully")

# -----------------------------
# LOAD CLEANED CSV FILES
# -----------------------------

files = glob.glob(f"{DATA_DIR}/*.csv")

all_dfs = []

for file in files:

    print("Loading:", file)

    df = pd.read_csv(file)

    season = os.path.basename(file).replace(".csv", "")

    df["season"] = season

    all_dfs.append(df)

df_all = pd.concat(all_dfs, ignore_index=True)

print("All cleaned datasets loaded")

# -----------------------------
# INSERT TEAMS
# -----------------------------

teams = set()

teams.update(df_all["home_team"].unique())
teams.update(df_all["away_team"].unique())

teams_df = pd.DataFrame({"team_name": list(teams)})

teams_df.to_sql(
    "teams",
    engine,
    if_exists="append",
    index=False
)

print("Teams inserted")

# -----------------------------
# INSERT SEASONS
# -----------------------------

seasons = df_all["season"].unique()

seasons_df = pd.DataFrame({"season_name": seasons})

seasons_df.to_sql(
    "seasons",
    engine,
    if_exists="append",
    index=False
)

print("Seasons inserted")

# -----------------------------
# BUILD TEAM MAP
# -----------------------------

teams_db = pd.read_sql("SELECT * FROM teams", engine)

team_map = dict(zip(teams_db.team_name, teams_db.team_id))

print("Team map created")

# -----------------------------
# BUILD SEASON MAP
# -----------------------------

seasons_db = pd.read_sql("SELECT * FROM seasons", engine)

season_map = dict(zip(seasons_db.season_name, seasons_db.season_id))

print("Season map created")

# -----------------------------
# PREPARE MATCH DATA
# -----------------------------

df_all["season_id"] = df_all["season"].map(season_map)

df_all["home_team_id"] = df_all["home_team"].map(team_map)

df_all["away_team_id"] = df_all["away_team"].map(team_map)

match_cols = [
    "season_id",
    "match_date",
    "home_team_id",
    "away_team_id",
    "home_goals",
    "away_goals",
    "home_shots",
    "away_shots",
    "home_shots_target",
    "away_shots_target",
    "home_fouls",
    "away_fouls",
    "home_corners",
    "away_corners",
    "home_yellow",
    "away_yellow",
    "home_red",
    "away_red"
]

match_cols = [c for c in match_cols if c in df_all.columns]

matches_df = df_all[match_cols]

print("Match dataframe prepared")

# -----------------------------
# INSERT MATCHES
# -----------------------------

matches_df.to_sql(
    "matches",
    engine,
    if_exists="append",
    index=False
)

print("Matches inserted")

print("EPL DATABASE BUILD COMPLETE")