import pandas as pd
import numpy as np

def simulate_group_stage(fixtures_df, groups, rng):

    team_to_group = {
        team: group
        for group, nations in groups.items()
        for team in nations
    }

    simulated_results = []

    for row in fixtures_df.itertuples():

        matrix = row.scoreline_matrix
        probabilities = matrix.flatten()

        sampled_index = rng.choice(
            len(probabilities),
            p=probabilities / probabilities.sum()
        )

        home_goals, away_goals = np.unravel_index(
            sampled_index,
            matrix.shape
        )

        simulated_results.append({
            "group": team_to_group[row.home_team],
            "home_team": row.home_team,
            "away_team": row.away_team,
            "home_goals": home_goals,
            "away_goals": away_goals
        })

    return pd.DataFrame(simulated_results)

def calculate_standings(results, groups):

    standings = {}

    for group, nations in groups.items():

        table = pd.DataFrame({
            "team": nations,
            "played": 0,
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "goals_for": 0,
            "goals_against": 0,
            "goal_difference": 0,
            "points": 0
        }).set_index("team")

        group_results = results[results["group"] == group]

        for match in group_results.itertuples():

            home = match.home_team
            away = match.away_team
            hg = match.home_goals
            ag = match.away_goals

            table.loc[home, "played"] += 1
            table.loc[away, "played"] += 1

            table.loc[home, "goals_for"] += hg
            table.loc[home, "goals_against"] += ag

            table.loc[away, "goals_for"] += ag
            table.loc[away, "goals_against"] += hg

            if hg > ag:
                table.loc[home, "wins"] += 1
                table.loc[away, "losses"] += 1
                table.loc[home, "points"] += 3

            elif hg < ag:
                table.loc[away, "wins"] += 1
                table.loc[home, "losses"] += 1
                table.loc[away, "points"] += 3

            else:
                table.loc[home, "draws"] += 1
                table.loc[away, "draws"] += 1
                table.loc[home, "points"] += 1
                table.loc[away, "points"] += 1

        table["goal_difference"] = (
            table["goals_for"] - table["goals_against"]
        )

        table = table.sort_values(
            ["points", "goal_difference", "goals_for"],
            ascending=False
        )

        table.insert(0, "position", range(1, len(table) + 1))

        standings[group] = table

    return standings

def get_qualifiers(standings, rng):

    automatic_qualifiers = []
    third_place_teams = []

    for group, table in standings.items():

        # Top two qualify automatically
        for position in [1, 2]:

            row = table.iloc[position - 1]

            automatic_qualifiers.append({
                "team": row.name,
                "group": group,
                "position": position,
                "points": row["points"],
                "goal_difference": row["goal_difference"],
                "goals_for": row["goals_for"],
                "qualification_type": "Automatic"
            })

        # Third-placed team enters the comparison
        row = table.iloc[2]

        third_place_teams.append({
            "team": row.name,
            "group": group,
            "position": 3,
            "points": row["points"],
            "goal_difference": row["goal_difference"],
            "goals_for": row["goals_for"],
            "qualification_type": "Third place"
        })

    third_place_table = pd.DataFrame(third_place_teams)

    # Random lottery resolves exact ties
    third_place_table["lottery"] = rng.random(
        len(third_place_table)
    )

    third_place_table = third_place_table.sort_values(
        ["points", "goal_difference", "goals_for", "lottery"],
        ascending=False
    )

    # Best eight third-placed teams qualify
    best_third = third_place_table.head(8).drop(
        columns="lottery"
    ).copy()

    best_third["qualification_type"] = "Best third"

    third_place_qualifiers = best_third.to_dict("records")

    qualified_teams = pd.DataFrame(
        automatic_qualifiers + third_place_qualifiers
    )

    return qualified_teams, best_third