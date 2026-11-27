import pandas as pd
import numpy as np

from src.model import dc_scoreline_probabilities, predict_expected_goals


def get_scoreline_matrix(
    team_a,
    team_b,
    model,
    rho,
    team_features,
    max_goals=10
):
    features_a = team_features[team_a]
    features_b = team_features[team_b]

    # Team A's expected goals
    lambda_a = predict_expected_goals(
        model,
        team_a,
        team_b,
        is_home=0,
        elo_diff=features_a["elo"] - features_b["elo"],
        form_diff=features_a["form_5"] - features_b["form_5"],
        team_gf_5=features_a["gf_5"],
        opponent_ga_5=features_b["ga_5"]
    )

    # Team B's expected goals
    lambda_b = predict_expected_goals(
        model,
        team_b,
        team_a,
        is_home=0,
        elo_diff=features_b["elo"] - features_a["elo"],
        form_diff=features_b["form_5"] - features_a["form_5"],
        team_gf_5=features_b["gf_5"],
        opponent_ga_5=features_a["ga_5"]
    )

    _, _, _, matrix = dc_scoreline_probabilities(
        lambda_a,
        lambda_b,
        rho,
        max_goals=max_goals
    )

    matrix = np.asarray(matrix, dtype=float)
    matrix /= matrix.sum()

    return matrix, lambda_a, lambda_b



def precompute_knockout_matrices(
    teams,
    model,
    rho,
    team_features_df,
    max_goals=10
):
    team_features = (
        team_features_df
        .set_index("team")
        .to_dict("index")
    )

    missing_teams = set(teams) - set(team_features)

    if missing_teams:
        raise ValueError(
            f"Missing pre-tournament features for: {missing_teams}"
        )

    scoreline_cache = {}

    for team_a in teams:
        for team_b in teams:

            if team_a != team_b:

                scoreline_cache[(team_a, team_b)] = get_scoreline_matrix(
                    team_a,
                    team_b,
                    model,
                    rho,
                    team_features,
                    max_goals
                )

    return scoreline_cache


def simulate_extra_time(lambda_a, lambda_b, rng):

    extra_a = rng.poisson(lambda_a / 3)
    extra_b = rng.poisson(lambda_b / 3)

    return extra_a, extra_b

def simulate_penalties(rng):

    penalties_a = int(np.sum(rng.random(5) < 0.75))
    penalties_b = int(np.sum(rng.random(5) < 0.75))

    if penalties_a != penalties_b:
        return penalties_a, penalties_b

    # Sudden death
    while True:

        score_a = rng.random() < 0.75
        score_b = rng.random() < 0.75

        if score_a:
            penalties_a += 1

        if score_b:
            penalties_b += 1

        if score_a != score_b:
            return penalties_a, penalties_b

def simulate_knockout_match(
    team_a,
    team_b,
    model,
    rho,
    rng,
    scoreline_cache):


    
    matrix, lambda_a, lambda_b = scoreline_cache[(team_a, team_b)]

    probabilities = matrix.flatten()

    sampled_index = rng.choice(
        len(probabilities),
        p=probabilities
    )

    fulltime_a, fulltime_b = np.unravel_index(
        sampled_index,
        matrix.shape
    )

    # Initialise extra time and penalties
    extra_a = 0
    extra_b = 0
    penalties_a = None
    penalties_b = None

    # Start with the full-time score
    final_a = fulltime_a
    final_b = fulltime_b

    # Extra time if level after 90 minutes
    if fulltime_a == fulltime_b:

        extra_a, extra_b = simulate_extra_time(
            lambda_a, lambda_b, rng
        )

        final_a += extra_a
        final_b += extra_b

    # Penalties if still level
    if final_a == final_b:

        penalties_a, penalties_b = simulate_penalties(rng)

        if penalties_a > penalties_b:
            winner = team_a
            loser = team_b
        else:
            winner = team_b
            loser = team_a

        decided_by = "Penalties"

    elif final_a > final_b:

        winner = team_a
        loser = team_b

        decided_by = (
            "Extra time" if fulltime_a == fulltime_b
            else "90 minutes"
        )

    else:

        winner = team_b
        loser = team_a

        decided_by = (
            "Extra time" if fulltime_a == fulltime_b
            else "90 minutes"
        )

    return {
        "team_a": team_a,
        "team_b": team_b,

        # Score after 90 minutes
        "fulltime_a": fulltime_a,
        "fulltime_b": fulltime_b,

        # Additional extra-time goals
        "extra_time_a": extra_a,
        "extra_time_b": extra_b,

        # Final score including extra time
        "score_a": final_a,
        "score_b": final_b,

        # Penalty shootout score
        "penalties_a": penalties_a,
        "penalties_b": penalties_b,

        "winner": winner,
        "loser": loser,
        "decided_by": decided_by
    }

def resolve_team(reference, match_results):

    if reference.startswith("M"):
        return match_results[reference]["winner"]

    elif reference.startswith(("W", "L")):

        match_id = "M" + reference[1:]
        previous_match = match_results[match_id]

        if reference.startswith("W"):
            return previous_match["winner"]
        else:
            return previous_match["loser"]

    else:
        return reference

def simulate_round(
    fixtures,
    match_results,
    model,
    rho,
    rng,
    scoreline_cache):
    
    round_results = []

    for match, team_a_ref, team_b_ref in fixtures:

        # Resolve teams from bracket references
        team_a = resolve_team(team_a_ref, match_results)
        team_b = resolve_team(team_b_ref, match_results)

        # Simulate match
        result = simulate_knockout_match(
            team_a,
            team_b,
            model,
            rho,
            rng,
            scoreline_cache
        )

        # Store match number
        result["match"] = match

        # Store result for future rounds
        match_results[match] = result

        round_results.append(result)

    return round_results