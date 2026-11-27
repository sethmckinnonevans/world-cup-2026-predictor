# Define a function to get a team's last 5 matches
def get_last5(history, team):
    matches = history.get(team, [])
    return matches[-5:] if len(matches) > 0 else []

import numpy as np

# Define a function to calculate a team's points 
def get_points(team, home_team, away_team, home_score, away_score):
    if home_score == away_score:
        return 1

    if team == home_team:
        return 3 if home_score > away_score else 0
    else:
        return 3 if away_score > home_score else 0


# Define a function to update history
def update_history(history, team, points, gf, ga, team_elo, opp_elo, match_date):
    if team not in history:
        history[team] = []

    history[team].append(
        (points, gf, ga, team_elo, opp_elo, match_date)
    )


# Define a function to calculate a teams form
def get_form(last5):
    if not last5: 
        return np.nan
    return sum(x[0] for x in last5) / len(last5)


# Define a function to calculate goals scored per game
def goals_scored(last5):
    if not last5:
        return np.nan
    return sum(x[1] for x in last5)/ len(last5)


# Define a function to calculate goals conceeded per game
def goals_against(last5):
    if not last5:
        return np.nan
    return sum(x[2] for x in last5) / len(last5)


# Define a function to calculate relative opposition strength
def relative_opp_strength(last5):
    if not last5:
        return np.nan

    elo_differences = [x[4] - x[3] for x in last5]

    return np.mean(elo_differences)

# Define a function to calculate days since last match
def days_since_last_match(history, team, match_date):
    matches = history.get(team, [])

    if not matches:
        return np.nan

    last_match_date = matches[-1][5]

    return (match_date - last_match_date).days

