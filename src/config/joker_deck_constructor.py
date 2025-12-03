"""
The Joker Deck Constructor (JDC) - (Stage 4.4)

This file is the single source of truth for game balance and deck composition.
It imports the "Palette" of unique jokers from master_joker_deck.py
and defines the final 52-card list, GAME_JOKER_DECK, with duplicates,
which will be imported by the game engine.

This separation follows the "Specification vs. Implementation" principle
defined in the project roadmap.
"""

from src.core.master_joker_deck import THE_JOKER_DECK

# --- Find Jokers from Palette ---
# A helper function to find jokers by name, ensuring we don't crash
# if a joker is renamed or removed from the master palette.
def find_joker(name):
    for joker in THE_JOKER_DECK:
        if joker.name == name:
            return joker
    # If we can't find a joker, we must return None.
    # The test suite will catch this.
    return None

# (NEW) Define our 7 unique jokers
JOKER_WILDFYRE = find_joker("WildFyre")
JOKER_7_IS_HEAVEN = find_joker("7 is Heaven")
JOKER_PAIR_UP = find_joker("Pair-up")
JOKER_HETEROPHOBIA = find_joker("Heterophobia")
JOKER_THE_BOUQUET = find_joker("The Bouquet")
JOKER_INVERTED = find_joker("The Inverted Joker")
JOKER_FREDDY = find_joker("Four Fingered Freddy")


# =====================================================================
# =================== DECK CONFIGURATION & FACTORY ====================
# =====================================================================

# Default Configuration (v1.6 Balance)
DEFAULT_DECK_CONFIG = {
    "WildFyre": 2,
    "7 is Heaven": 9,
    "Pair-up": 9,
    "Heterophobia": 8,
    "The Bouquet": 8,
    "The Inverted Joker": 8,
    "Four Fingered Freddy": 8
}

def create_joker_deck(config=None):
    """
    Creates a list of Joker objects based on a configuration dictionary.
    
    Args:
        config (dict): A dictionary mapping Joker Name (str) -> Count (int).
                       If None, uses DEFAULT_DECK_CONFIG.
                       
    Returns:
        list: A list of Joker objects (the deck).
    """
    if config is None:
        config = DEFAULT_DECK_CONFIG
        
    deck = []
    for joker_name, count in config.items():
        joker = find_joker(joker_name)
        if joker:
            deck.extend([joker] * count)
        else:
            # If a configured joker isn't found in the palette, we skip it
            # (or could log a warning). For now, we just skip.
            pass
            
    return deck

# =====================================================================
# =================== FINAL 52-CARD DECKLIST ==========================
# =====================================================================

# This is the "Decklist" (Implementation)
# Maintained for backward compatibility with game_logic.py
GAME_JOKER_DECK = create_joker_deck()