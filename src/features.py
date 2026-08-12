# Define a function to get a team's last 5 matches
def get_last5(history, team):
    matches = history.get(team, [])
    return matches[-5:] if len(matches) > 0 else []


# Define a function to calculate a team's points 
def get_points(team, home_team, away_team, home_score, away_score):
    if home_score == away_score:
        return 1

    if team == home_team:
        return 3 if home_score > away_score else 0
    else:
        return 3 if away_score > home_score else 0


# Define a function to update history
def update_history(history, team, points, gf, ga, opp_elo):
    if team not in history:
        history[team] = []

    history[team].append((points,gf,ga,opp_elo))


# Define a function to calculate a teams form
def get_form(last5):
    if not last5: 
        return 0
    return sum(x[0] for x in last5) / len(last5)


# Define a function to calculate goals scored per game
def goals_scored(last5):
    if not last5:
        return 0
    return sum(x[1] for x in last5)/ len(last5)


# Define a function to calculate goals conceeded per game
def goals_against(last5):
    if not last5:
        return 0
    return sum(x[2] for x in last5) / len(last5)


# Define a function to calculate opponent average strength
def opp_strength(last5):
    if not last5:
        return 0
    return sum(x[3] for x in last5) / len(last5)