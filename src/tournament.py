import pandas as pd
import numpy as np

from src.group_stage import (
    simulate_group_stage,
    calculate_standings,
    get_qualifiers
)

from src.knockout_stage import (
    simulate_round,
    simulate_knockout_match)

# ==========================================
# Third-Place Team Allocation
# ==========================================

def allocate_third_places(best_third, rng):

    third_place_slots = [
        "3ABCDF",
        "3CDFGH",
        "3CEFHI",
        "3EHIJK",
        "3BEFIJ",
        "3AEHIJ",
        "3EFGIJ",
        "3DEIJL"
    ]

    # Work with a copy so the original standings remain unchanged
    third_qualifiers = best_third.to_dict("records")

    # Randomise search order
    rng.shuffle(third_qualifiers)

    # Allocate the most restrictive slots first
    third_place_slots = sorted(
        third_place_slots,
        key=lambda slot: sum(
            team["group"] in slot[1:]
            for team in third_qualifiers
        )
    )

    # Keep allocation local to this tournament
    third_place_allocation = {}

    def backtrack(slots, available_teams):

        if not slots:
            return True

        slot = slots[0]

        eligible_teams = [
            team for team in available_teams
            if team["group"] in slot[1:]
        ]

        rng.shuffle(eligible_teams)

        for team in eligible_teams:

            third_place_allocation[slot] = team["team"]

            remaining_teams = [
                t for t in available_teams
                if t["team"] != team["team"]
            ]

            if backtrack(slots[1:], remaining_teams):
                return True

            del third_place_allocation[slot]

        return False

    success = backtrack(
        third_place_slots,
        third_qualifiers
    )

    if not success:
        raise ValueError("No valid third-place allocation found!")

    return third_place_allocation

# ==========================================
# Build Round of 32 Team Lookup
# ==========================================

def build_team_lookup(qualified_teams, third_place_allocation):

    # Only include automatic qualifiers
    team_lookup = {
        f"{row.position}{row.group}": row.team
        for row in qualified_teams.itertuples()
        if row.position in [1, 2]
    }

    # Add the eight allocated third-place teams
    team_lookup.update(third_place_allocation)

    return team_lookup

# ==========================================
# Official Knockout Bracket
# ==========================================

ROUND_OF_32 = [
    ("M73", "2A", "2B"),
    ("M74", "1E", "3ABCDF"),
    ("M75", "1F", "2C"),
    ("M76", "1C", "2F"),
    ("M77", "1I", "3CDFGH"),
    ("M78", "2E", "2I"),
    ("M79", "1A", "3CEFHI"),
    ("M80", "1L", "3EHIJK"),
    ("M81", "1D", "3BEFIJ"),
    ("M82", "1G", "3AEHIJ"),
    ("M83", "2K", "2L"),
    ("M84", "1H", "2J"),
    ("M85", "1B", "3EFGIJ"),
    ("M86", "1J", "2H"),
    ("M87", "1K", "3DEIJL"),
    ("M88", "2D", "2G")
]

ROUND_OF_16 = [
    ("M89", "W74", "W77"),
    ("M90", "W73", "W75"),
    ("M91", "W76", "W78"),
    ("M92", "W79", "W80"),
    ("M93", "W83", "W84"),
    ("M94", "W81", "W82"),
    ("M95", "W86", "W88"),
    ("M96", "W85", "W87")
]

QUARTER_FINALS = [
    ("M97", "W89", "W90"),
    ("M98", "W93", "W94"),
    ("M99", "W91", "W92"),
    ("M100", "W95", "W96")
]

SEMI_FINALS = [
    ("M101", "W97", "W98"),
    ("M102", "W99", "W100")
]

THIRD_PLACE = [
    ("M103", "L101", "L102")
]

FINAL = [
    ("M104", "W101", "W102")
]


# ==========================================
# Simulate One Complete World Cup
# ==========================================

def simulate_tournament(
    fixtures_df,
    groups,
    model,
    rho,
    rng,
    scoreline_cache):
    
    # --------------------------------------
    # 1. Simulate Group Stage
    # --------------------------------------

    group_results = simulate_group_stage(
        fixtures_df,
        groups,
        rng
    )

    standings = calculate_standings(
        group_results,
        groups
    )

    # --------------------------------------
    # 2. Determine Qualifiers
    # --------------------------------------

    qualified_teams, best_third = get_qualifiers(
        standings,
        rng
    )

    third_place_allocation = allocate_third_places(
        best_third,
        rng
    )

    team_lookup = build_team_lookup(
        qualified_teams,
        third_place_allocation
    )

    if len(team_lookup) != 32:
        raise ValueError(
            f"Expected 32 knockout teams, got {len(team_lookup)}"
        )

    # --------------------------------------
    # 3. Simulate Knockout Stage
    # --------------------------------------

    match_results = {}
    
    # Resolve Round of 32 bracket slots to team names
    round_of_32_fixtures = [
        (
            match,
            team_lookup[team_a],
            team_lookup[team_b]
        )
        for match, team_a, team_b in ROUND_OF_32
    ]
    
    for match, team_a, team_b in round_of_32_fixtures:
    
        result = simulate_knockout_match(
            team_a,
            team_b,
            model,
            rho,
            rng,
            scoreline_cache
        )
    
        result["match"] = match
        match_results[match] = result

    # Subsequent rounds resolve W/L references
    # from previous knockout matches
    for fixtures in [
        ROUND_OF_16,
        QUARTER_FINALS,
        SEMI_FINALS,
        THIRD_PLACE,
        FINAL
    ]:

        simulate_round(
            fixtures,
            match_results,
            model,
            rho,
            rng,
            scoreline_cache
        )
    # --------------------------------------
    # 4. Determine Final Finishing Positions
    # --------------------------------------

    # Use the midpoint of each elimination range
    # for teams finishing outside the top four

    finishing_positions = {
        team: 40.5
        for teams in groups.values()
        for team in teams
    }

    # Round of 32 losers: positions 17–32
    for result in [
        match_results[match]
        for match, _, _ in ROUND_OF_32
    ]:
        finishing_positions[result["loser"]] = 24.5

    # Round of 16 losers: positions 9–16
    for result in [
        match_results[match]
        for match, _, _ in ROUND_OF_16
    ]:
        finishing_positions[result["loser"]] = 12.5

    # Quarter-final losers: positions 5–8
    for result in [
        match_results[match]
        for match, _, _ in QUARTER_FINALS
    ]:
        finishing_positions[result["loser"]] = 6.5

    # Third-place match
    third_result = match_results["M103"]

    finishing_positions[third_result["winner"]] = 3
    finishing_positions[third_result["loser"]] = 4

    # Final
    final_result = match_results["M104"]

    finishing_positions[final_result["winner"]] = 1
    finishing_positions[final_result["loser"]] = 2

    # --------------------------------------
    # 5. Return Tournament Results
    # --------------------------------------

    knockout_results = pd.DataFrame.from_dict(
        match_results,
        orient="index"
    )

    return {
        "group_results": group_results,
        "standings": standings,
        "qualified_teams": qualified_teams,
        "best_third": best_third,
        "third_place_allocation": third_place_allocation,
        "knockout_results": knockout_results,
        "finishing_positions": finishing_positions,
        "champion": final_result["winner"],
        "runner_up": final_result["loser"],
        "third": third_result["winner"],
        "fourth": third_result["loser"]
    }