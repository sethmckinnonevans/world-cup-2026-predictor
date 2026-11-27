## 2026 FIFA World Cup Simulation

A statistical modelling and Monte Carlo simulation project exploring possible outcomes of the 2026 FIFA World Cup. The project uses historical international football results to estimate match probabilities, simulate the tournament and compare model predictions with betting market expectations.

### Project Overview

The objective was to develop a statistical model capable of estimating international match outcomes and use it to simulate the expanded 48-team 2026 FIFA World Cup.

The project combines Poisson regression, the Dixon–Coles adjustment and Monte Carlo simulation to estimate team performance and tournament progression probabilities.

### Methodology

1. Data Processing and Feature Engineering

Historical international match results were processed to construct predictive features, including:
- Team and opponent strength
- Elo rating differences
- Recent form
- Goals scored and conceded in previous matches
- Home advantage

2. Statistical Modelling

Several modelling approaches were explored, including machine learning classifiers and Poisson regression.

The final model uses a time-weighted Poisson regression with a Dixon–Coles adjustment to account for dependencies between low-scoring outcomes.

3. Model Evaluation

Models were evaluated using a held-out test dataset and compared using:
- Accuracy
- Log loss
- Brier score
- Macro F1 score
- Class-specific F1 scores

The Weighted Dixon–Coles model was selected based on its probabilistic performance and suitability for generating scoreline distributions.

4. Monte Carlo Tournament Simulation

The final model was used to estimate expected goals for each fixture. These estimates were converted into scoreline probability matrices and used to simulate individual matches.

The complete tournament was simulated 10,000 times, accounting for:
- Group-stage standings and qualification
- The Round of 32 and subsequent knockout rounds
- Extra time and penalty shootouts
- Tournament progression and winner probabilities

### Results

The simulation produces estimates for:
- Group-stage finishing positions
- Knockout-stage progression
- Tournament winner probabilities

It also investiagtes differences between model estimates and betting market probabilities as well as identifying underdogs, dark horses and potential underperformers.

See the project website for the full methodology, visualisations and analysis:

**[View the full project →](https://expectedxg.com/world-cup-simulation)**

### Source Code

The `src/` directory contains the data processing, feature engineering, modelling and tournament simulation scripts.

| File | Description |
|---|---|
| `elo.py` | Calculates and updates international team Elo ratings based on historical match results. |
| `features.py` | Engineers predictive features, including Elo differences, recent form, goals scored and goals conceded. |
| `model.py` | Loads the trained Poisson regression model and generates expected goals and Dixon–Coles-adjusted scoreline probabilities. |
| `group_stage.py` | Simulates group-stage fixtures, calculates group standings and determines qualification for the knockout stages. |
| `knockout_stage.py` | Simulates knockout fixtures, including extra time and penalty shootouts. |
| `tournament.py` | Coordinates the full Monte Carlo tournament simulation and aggregates team progression probabilities. |

### Model Exports

The `model_exports/` directory contains the trained model and associated metadata.

- `weighted_poisson_glm.pkl` – Fitted weighted Poisson regression model.
- `model_metadata.json` – Model metadata, including the Dixon–Coles correlation parameter.

### Limitations

The model relies on historical international results and does not explicitly account for player availability, injuries, tactical matchups or changes in team strength during the tournament.

Extra-time scoring and penalty shootouts are also represented using simplifying assumptions. Consequently, simulation probabilities should be interpreted as estimates rather than definitive predictions.

### Portfolio

Explore more of my football analytics and data science projects at:

**[expectedxg.com](https://expectedxg.com)**