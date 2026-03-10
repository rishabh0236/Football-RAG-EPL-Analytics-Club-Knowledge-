from tools.sql_tool import run_sql_query

query = """
SELECT t.team_name, SUM(home_goals) as goals
FROM matches m
JOIN teams t ON m.home_team_id = t.team_id
GROUP BY t.team_name
ORDER BY goals DESC
LIMIT 5;
"""

print(run_sql_query(query))