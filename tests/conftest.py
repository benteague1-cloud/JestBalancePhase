"""
This module contains shared utilities extracted from Last_good_fix_run_tests.py.
It includes functions and data structures used for testing and game logic.
"""

# Import statements for THE_JOKER_DECK and GAME_JOKER_DECK
try:
    from src.core.master_joker_deck import THE_JOKER_DECK
except ImportError:
    THE_JOKER_DECK = []

try:
    from src.config.joker_deck_constructor import GAME_JOKER_DECK
except ImportError:
    GAME_JOKER_DECK = []

def find_joker_by_name(deck, name):
    """
    Finds the first joker with a matching name from the given deck.

    Args:
        deck (list): A list of Joker objects to search through.
        name (str): The name of the joker to find.

    Returns:
        Joker or None: The Joker object if found, otherwise None.
    """
    for joker in deck:
        if joker.name == name:
            return joker
    return None

EXPECTED_JOKERS = {
    """
    A dictionary defining the expected jokers and their effect types.
    This is used for validation against the master joker deck.
    """
    # name: effect_type

    # --- Wildcards (1) ---
    "WildFyre": "wildcard",

    # --- Conditional Boosts (18) ---
    "2-boost": "rank_conditional_boost",          # (NEW v3.0)
    "3-boost": "rank_conditional_boost",          # (NEW v3.0)
    "4-boost": "rank_conditional_boost",          # (NEW v3.0)
    "5-boost": "rank_conditional_boost",          # (NEW v3.0)
    "6-boost": "rank_conditional_boost",          # (NEW v3.0)
    "7 is Heaven": "rank_conditional_boost",
    "8 is... Great?": "rank_conditional_boost",
    "9 Lives": "rank_conditional_boost",
    "10-boost": "rank_conditional_boost",         # (NEW v3.0)
    "Jack-boost": "rank_conditional_boost",       # (NEW v3.0)
    "Queen-boost": "rank_conditional_boost",      # (NEW v3.0)
    "King-boost": "rank_conditional_boost",       # (NEW v3.0)
    "Ace-boost": "rank_conditional_boost",        # (NEW v3.0)

    "Pair-up": "boost",
    "Two-Pair-up": "boost",
    "Trip-up": "boost",
    "Flush-up": "boost",
    "Full-up": "boost",

    # --- Global Rules (3) ---
    "Heterophobia": "global_rule_change",
    "The Inverted Joker": "global_rule_change",
    "Equaliser": "global_rule_change",

    # --- Player Rules (2) ---
    "The Bouquet": "player_rule_change",
    "Four Fingered Freddy": "player_rule_change",

    # TOTAL: 1 + 18 + 3 + 2 = 24 Jokers
}