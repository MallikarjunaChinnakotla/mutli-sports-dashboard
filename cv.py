import os
import csv

# Base folder
DATA_DIR = "sports_dashboard/data"

# CSV structure per sport
SPORTS_HEADERS = {
    "cricket": {
        "tournaments": ["tournament_id", "tournament_name", "start_date", "end_date", "location"],
        "teams": ["team_id", "team_name", "tournament_id"],
        "players": ["player_id", "player_name", "team_id"],
        "matches": ["match_id", "tournament_id", "team1_id", "team2_id", "match_date", "venue", "overs_per_innings"],
        "scores": ["match_id", "innings", "over", "ball", "batsman", "bowler", "runs", "extras", "wicket"]
    },
    "football": {
        "tournaments": ["tournament_id", "tournament_name", "start_date", "end_date", "location"],
        "teams": ["team_id", "team_name", "tournament_id"],
        "players": ["player_id", "player_name", "team_id"],
        "matches": ["match_id", "tournament_id", "team1_id", "team2_id", "match_date", "venue"],
        "scores": ["match_id", "minute", "event_type", "team_id", "player_id"]
    },
    "basketball": {
        "tournaments": ["tournament_id", "tournament_name", "start_date", "end_date", "location"],
        "teams": ["team_id", "team_name", "tournament_id"],
        "players": ["player_id", "player_name", "team_id"],
        "matches": ["match_id", "tournament_id", "team1_id", "team2_id", "match_date", "venue"],
        "scores": ["match_id", "quarter", "minute", "event_type", "player_id", "team_id", "points"]
    },
    "kabaddi": {
        "tournaments": ["tournament_id", "tournament_name", "start_date", "end_date", "location"],
        "teams": ["team_id", "team_name", "tournament_id"],
        "players": ["player_id", "player_name", "team_id"],
        "matches": ["match_id", "tournament_id", "team1_id", "team2_id", "match_date", "venue"],
        "scores": ["match_id", "minute", "event_type", "player_id", "team_id", "points"]
    },
    "volleyball": {
        "tournaments": ["tournament_id", "tournament_name", "start_date", "end_date", "location"],
        "teams": ["team_id", "team_name", "tournament_id"],
        "players": ["player_id", "player_name", "team_id"],
        "matches": ["match_id", "tournament_id", "team1_id", "team2_id", "match_date", "venue"],
        "scores": ["match_id", "set_number", "point_number", "team_id", "player_id", "event_type"]
    }
}

# Ensure base directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Create CSV files
for sport, files in SPORTS_HEADERS.items():
    for file_name, headers in files.items():
        file_path = os.path.join(DATA_DIR, f"{sport}_{file_name}.csv")
        
        # Only create if file doesn't exist
        if not os.path.exists(file_path):
            with open(file_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
            print(f"✅ Created: {file_path}")
        else:
            print(f"⚠️ Already exists: {file_path}")

print("\nAll CSV files are ready!")

