import wikipedia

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

teams = list(set(TEAM_RENAME_MAP.values()))

documents = []

for team in teams:

    try:

        page = wikipedia.page(team + " F.C.")

        text = page.content

        documents.append({
            "team": team,
            "text": text
        })

        print("Scraped:", team)

    except:

        try:

            page = wikipedia.page(team)

            documents.append({
                "team": team,
                "text": page.content
            })

            print("Scraped:", team)

        except:

            print("Failed:", team)

print("Total documents:", len(documents))

import json

with open("team_documents.json", "w", encoding="utf-8") as f:

    json.dump(documents, f, indent=2)