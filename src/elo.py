# Define a function to calculate the expected result
def expected_result(home_elo, away_elo, neutral = True, home_adv = 100):

    if not neutral:
        home_elo = home_elo + home_adv

    dr = home_elo - away_elo

    return 1 / (10 ** (-dr / 400) + 1)


# Define a function to calculate the goal difference index
def goal_difference_index(home_score, away_score):

    N = home_score - away_score

    if N <= 1:
        return 1 

    elif N == 2:
        return 1.5

    return (11 + N) / 8


# Define a function to calculate the match result
def result(home_score, away_score):

    if home_score > away_score:
        return 1

    elif home_score == away_score:
        return 0.5

    return 0


