"""
Test Configuration Module

This file contains test-specific helper functions and configuration data
extracted from run_tests.py as part of its modularization.
"""

def find_joker_by_name(deck, name):
    """Finds the first joker with a matching name from the deck."""
    for joker in deck:
        if joker.name == name:
            return joker
    return None

# =====================================================================
# ================= TEST SUITE CONFIGURATION (UPDATED) ================
# =====================================================================
EXPECTED_JOKERS = {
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