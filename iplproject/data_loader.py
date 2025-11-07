import os
import django
import pandas as pd
from dotenv import load_dotenv

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'iplproject.settings')
django.setup()
load_dotenv()

from iplapp.models import Match, Delivery

matches_df = pd.read_csv(os.getenv("MATCH_DATA"))
deliveries_df = pd.read_csv(os.getenv("DELIVERY_DATA"))

print("Loading Matches...")
matches_to_insert = []

for _, row in matches_df.iterrows():
    match_date = pd.to_datetime(row['date']).date() if pd.notna(row['date']) else None

    matches_to_insert.append(Match(
        id=int(row['id']),  # Use CSV ID directly
        season=int(row['season']),
        city=row['city'] if pd.notna(row['city']) else None,
        date=match_date,
        team1=row['team1'],
        team2=row['team2'],
        toss_winner=row['toss_winner'] if pd.notna(row['toss_winner']) else None,
        toss_decision=row['toss_decision'] if pd.notna(row['toss_decision']) else None,
        result=row['result'] if pd.notna(row['result']) else None,
        dl_applied=int(row['dl_applied']),
        winner=row['winner'] if pd.notna(row['winner']) else None,
        win_by_runs=int(row['win_by_runs']),
        win_by_wickets=int(row['win_by_wickets']),
        player_of_match=row['player_of_match'] if pd.notna(row['player_of_match']) else None,
        venue=row['venue'] if pd.notna(row['venue']) else None,
        umpire1=row['umpire1'] if pd.notna(row['umpire1']) else None,
        umpire2=row['umpire2'] if pd.notna(row['umpire2']) else None,
    ))

Match.objects.bulk_create(matches_to_insert)
print(f"{len(matches_to_insert)} Matches loaded successfully")


print("Loading Deliveries...")
match_dict = {m.id: m for m in Match.objects.all()}
deliveries_to_insert = []

for _, row in deliveries_df.iterrows():
    match = match_dict.get(int(row['match_id']))
    deliveries_to_insert.append(Delivery(
        match=match,
        inning=int(row['inning']),
        batting_team=row['batting_team'],
        bowling_team=row['bowling_team'],
        over=int(row['over']),
        ball=int(row['ball']),
        batsman=row['batsman'],
        non_striker=row['non_striker'],
        bowler=row['bowler'],
        is_super_over=int(row['is_super_over']),
        wide_runs=int(row['wide_runs']),
        bye_runs=int(row['bye_runs']),
        legbye_runs=int(row['legbye_runs']),
        noball_runs=int(row['noball_runs']),
        penalty_runs=int(row['penalty_runs']),
        batsman_runs=int(row['batsman_runs']),
        extra_runs=int(row['extra_runs']),
        total_runs=int(row['total_runs']),
        player_dismissed=row['player_dismissed'] if pd.notna(row['player_dismissed']) else None,
        dismissal_kind=row['dismissal_kind'] if pd.notna(row['dismissal_kind']) else None,
        fielder=row['fielder'] if pd.notna(row['fielder']) else None,
    ))

Delivery.objects.bulk_create(deliveries_to_insert)
print(f"{len(deliveries_to_insert)} Deliveries loaded successfully")
