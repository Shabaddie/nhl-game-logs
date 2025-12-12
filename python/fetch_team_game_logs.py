import requests
import json
import time
import sys

# Force UTF-8 for terminal output
sys.stdout.reconfigure(encoding='utf-8')

# List of NHL team abbreviations
teams = ["ANA","ARI","BOS","BUF","CAR","CBJ","CGY","CHI","COL","DAL","DET",
         "EDM","FLA","LAK","MIN","MTL","NSH","NJD","NYI","NYR","OTT","PHI",
         "PIT","SEA","SJS","STL","TBL","TOR","VAN","VGK","WPG","WSH"]

# Only 2025–2026 season
season = 20252026
game_type = 2  # Regular season
output_file = f"nhl_game_logs_{season}.json"

print(f"\nFetching data for season {season}...")

all_logs = {}

def fetch_with_retry(url, retries=5, delay=2):
    """Fetch URL with retry on failure."""
    for _ in range(retries):
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return response
            else:
                print(f"    Status {response.status_code}, retrying...")
        except requests.exceptions.RequestException as e:
            print(f"    Request error: {e}, retrying in {delay} sec...")
        time.sleep(delay)
    return None

for team_abbr in teams:
    print(f"  Fetching roster for {team_abbr}...")
    roster_url = f"https://api-web.nhle.com/v1/roster/{team_abbr}/{season}"
    resp = fetch_with_retry(roster_url)
    if not resp:
        print(f"    Failed to fetch roster for {team_abbr}")
        continue

    roster_json = resp.json()
    players = []
    for group in ["forwards", "defensemen", "goalies"]:
        players += roster_json.get(group, [])

    all_logs[team_abbr] = {}

    for player in players:
        player_id = player["id"]
        full_name = f"{player['firstName']['default']} {player['lastName']['default']}"
        print(f"    Fetching stats for {full_name}...")

        player_url = f"https://api-web.nhle.com/v1/player/{player_id}/game-log/{season}/{game_type}"
        player_resp = fetch_with_retry(player_url)
        if player_resp:
            all_logs[team_abbr][full_name] = player_resp.json()
        else:
            print(f"      Failed to fetch stats for {full_name}")

        time.sleep(0.03)  # polite pause to reduce aborted connections

# Save season data to JSON
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_logs, f, indent=2, ensure_ascii=False)

print(f"Finished season {season}. Saved to {output_file}")
