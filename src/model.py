import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import poisson


# ==========================================
# Load Trained Model
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

def load_model():
    model_path = PROJECT_ROOT / "model_exports" / "weighted_poisson_glm.pkl"
    metadata_path = PROJECT_ROOT / "model_exports" / "model_metadata.json"

    model = sm.load(model_path)

    with open(metadata_path, "r") as f:
        metadata = json.load(f)

    rho = metadata["rho"]

    return model, rho


# ==========================================
# Dixon-Coles Scoreline Probabilities
# ==========================================

def dc_scoreline_probabilities(
    lambda_home,
    lambda_away,
    rho,
    max_goals=10
):
    goals = np.arange(max_goals + 1)

    home_probs = poisson.pmf(goals, lambda_home)
    away_probs = poisson.pmf(goals, lambda_away)

    score_matrix = np.outer(home_probs, away_probs)

    score_matrix[0, 0] *= (
        1 - lambda_home * lambda_away * rho
    )
    score_matrix[1, 0] *= (
        1 + lambda_away * rho
    )
    score_matrix[0, 1] *= (
        1 + lambda_home * rho
    )
    score_matrix[1, 1] *= (1 - rho)

    home_win = np.tril(score_matrix, k=-1).sum()
    draw = np.trace(score_matrix)
    away_win = np.triu(score_matrix, k=1).sum()

    return home_win, draw, away_win, score_matrix


# ==========================================
# Expected Goals Prediction
# ==========================================

def predict_expected_goals(
    model,
    team,
    opponent,
    is_home,
    elo_diff,
    form_diff,
    team_gf_5,
    opponent_ga_5
):
    prediction_data = pd.DataFrame({
        "team": [team],
        "opponent": [opponent],
        "is_home": [is_home],
        "elo_diff": [elo_diff],
        "form_diff": [form_diff],
        "team_gf_5": [team_gf_5],
        "opponent_ga_5": [opponent_ga_5]
    })

    return float(model.predict(prediction_data).iloc[0])
