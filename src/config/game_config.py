"""
Jest Configuration File
Controls all balancing variables for the simulation.
"""

# Economy Constants
ECONOMY = {
    "NUM_HANDS": 5,
    "STARTING_COLLECTION_SIZE": 2,
    "WINNER_BOARD_PICKS": 2,    
    "RUNNER_UP_BOARD_PICKS": 1,
    "CARDS_IN_SHOE": 104  # 2 Decks
}

# Action Costs (Defined as "Source -> Destination")
ACTIONS = {
    "BET": {
        "cost_source": "collection",
        "cost_qty": 1,
        "destination": "pot"
    },
    "EXCHANGE": {
        "cost_source": "hole_hand",
        "cost_qty": 1,
        "destination": "shoe_bottom", # Recycled
        "benefit": "draw_1_hidden"
    }
}

# Weighting & Balancing
WEIGHTING = {
    "HAND_WIN_VP": 50,
    "FINALE_SCORING_MULTIPLIER": 1.0
}

SCORING_CONFIG = {
    "HAND_WIN_VP": 50,
    "FINALE_MULTIPLIER": 1.0
}

# The Master Scoring Table (Used by Evaluator & Agents)
# Includes Standard and Extended Ranks
SCORING_TABLE = {
    # -- Extended Meta-Hands --
    "JEST_8_KIND": 5000,
    "DOUBLE_ROYAL": 4000,
    "7_KIND": 2500,
    "CRIMSON_TIDE": 2000, # Flush 10+
    "6_KIND": 1500,
    "5_KIND": 1000,
    
    # -- Standard Poker Hands --
    "ROYAL_FLUSH": 800,
    "STRAIGHT_FLUSH": 500,
    "QUADS": 400,
    "FULL_HOUSE": 300,
    "FLUSH": 200,
    "STRAIGHT": 150,
    "TRIPS": 100,
    "TWO_PAIR": 50,
    "PAIR": 20,
    "HIGH_CARD": 5
}

# Bonuses for Variable Length Hands
EXTENSION_BONUSES = {
    "FLUSH_PER_EXTRA_CARD": 20,
    "STRAIGHT_PER_EXTRA_CARD": 20
}
