from src.core.definitions import Joker

"""
This file defines the master list of all Jokers in the game,
as per the 'Full Joker Deck Implementation' (Stage 4.3) of the project roadmap.

(v3.0) This file is now expanded with all rank-based "Variations" as per Stage 4.4.

This list is the single source of truth for creating a new JokerDeck.
"""

THE_JOKER_DECK = [
    
    # === WILDCARD JOKERS (1) ===
    
    Joker(
        name="WildFyre", 
        nl_effect="This card is a wildcard. It can be used as any rank or suit.", 
        effect_type="wildcard"
    ),

    # === CONDITIONAL BOOST JOKERS (24) ===
    
    # --- Rank Conditional Boosts (13) ---
    Joker(
        name="2-boost",
        nl_effect="If your 7-card pool contains a 2, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '2', 'modifier': 2.0}
    ),
    Joker(
        name="3-boost",
        nl_effect="If your 7-card pool contains a 3, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '3', 'modifier': 2.0}
    ),
    Joker(
        name="4-boost",
        nl_effect="If your 7-card pool contains a 4, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '4', 'modifier': 2.0}
    ),
    Joker(
        name="5-boost",
        nl_effect="If your 7-card pool contains a 5, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '5', 'modifier': 2.0}
    ),
    Joker(
        name="6-boost",
        nl_effect="If your 7-card pool contains a 6, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '6', 'modifier': 2.0}
    ),
    Joker(
        name="7 is Heaven",
        nl_effect="If your 7-card pool contains a 7, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '7', 'modifier': 2.0}
    ),
    Joker(
        name="8 is... Great?",
        nl_effect="If your 7-card pool contains an 8, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '8', 'modifier': 2.0}
    ),
    Joker(
        name="9 Lives",
        nl_effect="If your 7-card pool contains a 9, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '9', 'modifier': 2.0}
    ),
    Joker(
        name="10-boost",
        nl_effect="If your 7-card pool contains a 10, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': '10', 'modifier': 2.0}
    ),
    Joker(
        name="Jack-boost",
        nl_effect="If your 7-card pool contains a Jack, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': 'Jack', 'modifier': 2.0}
    ),
    Joker(
        name="Queen-boost",
        nl_effect="If your 7-card pool contains a Queen, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': 'Queen', 'modifier': 2.0}
    ),
    Joker(
        name="King-boost",
        nl_effect="If your 7-card pool contains a King, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': 'King', 'modifier': 2.0}
    ),
    Joker(
        name="Ace-boost",
        nl_effect="If your 7-card pool contains an Ace, your hand rank is +2.",
        effect_type="rank_conditional_boost",
        effect_params={'target_rank': 'Ace', 'modifier': 2.0}
    ),
    
    # --- Hand Type Boosts (11) ---
    Joker(
        name="High-up",
        nl_effect="If your best 5-card hand is High Card, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'High Card', 'modifier': 2.0}
    ),
    Joker(
        name="Pair-up",
        nl_effect="If your best 5-card hand is a Pair, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Pair', 'modifier': 2.0}
    ),
    Joker(
        name="Two-Pair-up",
        nl_effect="If your best 5-card hand is Two Pair, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Two Pair', 'modifier': 2.0}
    ),
    Joker(
        name="Trip-up",
        nl_effect="If your best 5-card hand is Three of a kind, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Three of a kind', 'modifier': 2.0}
    ),
    Joker(
        name="Straight-up",
        nl_effect="If your best hand is a Straight (5 or 4 card), your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': ['Straight', '4-Card Straight'], 'modifier': 2.0}
    ),
    Joker(
        name="Flush-up",
        nl_effect="If your best hand is a Flush (5 or 4 card), your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': ['Flush', '4-Card Flush'], 'modifier': 2.0}
    ),
    Joker(
        name="Full-up",
        nl_effect="If your best 5-card hand is a Full House, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Full House', 'modifier': 2.0}
    ),
    Joker(
        name="Quad-up",
        nl_effect="If your best 5-card hand is Four of a kind, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Four of a kind', 'modifier': 2.0}
    ),
    Joker(
        name="Straight Flush-up",
        nl_effect="If your best hand is a Straight Flush (5 or 4 card), your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': ['Straight Flush', '4-Card Straight Flush'], 'modifier': 2.0}
    ),
    Joker(
        name="Royal-up",
        nl_effect="If your best 5-card hand is a Royal Flush, your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': 'Royal Flush', 'modifier': 2.0}
    ),
    Joker(
        name="Bouquet-up",
        nl_effect="If your best hand is a Bouquet (any tier), your hand rank is +2.0.",
        effect_type="boost",
        effect_params={'target_hand': ['Bouquet A', 'Bouquet B', 'Bouquet C', 'Bouquet D'], 'modifier': 2.0}
    ),


    # === GLOBAL RULE JOKERS (3) ===
    
    Joker(
        name="Heterophobia",
        nl_effect="If this joker is in play, 'Straight' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Straight'}
    ),
    
    Joker(
        name="The Inverted Joker",
        nl_effect="The lowest hand wins. All rankings (hand, card, suit, index) are inverted.",
        effect_type="global_rule_change",
        effect_params={'rule': 'lowball'}
    ),

    Joker(
        name="Pair_negated",
        nl_effect="If this joker is in play, 'Pair' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Pair'}
    ),

    Joker(
        name="Two Pair_negated",
        nl_effect="If this joker is in play, 'Two Pair' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Two Pair'}
    ),

    Joker(
        name="Three of a kind_negated",
        nl_effect="If this joker is in play, 'Three of a kind' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Three of a kind'}
    ),

    Joker(
        name="Flush_negated",
        nl_effect="If this joker is in play, 'Flush' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Flush'}
    ),

    Joker(
        name="Full House_negated",
        nl_effect="If this joker is in play, 'Full House' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Full House'}
    ),

    Joker(
        name="Four of a kind_negated",
        nl_effect="If this joker is in play, 'Four of a kind' is not a valid hand type for any player.",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_hand', 'hand_type': 'Four of a kind'}
    ),
    
    Joker(
        name="Equaliser",
        nl_effect="negates all other jokers",
        effect_type="global_rule_change",
        effect_params={'rule': 'negate_all_jokers'}
    ),
    
    # === PLAYER RULE JOKERS (2) ===
    
    Joker(
        name="The Bouquet",
        nl_effect="Unlocks the 4-card 'Bouquet' hand type (4 different suits, min 1 face/ace).",
        effect_type="player_rule_change",
        effect_params={'rule': 'allow_bouquet'}
    ),
    
    Joker(
        name="Four Fingered Freddy",
        nl_effect="five-card hands can now be made with only 4-cards",
        effect_type="player_rule_change",
        effect_params={'rule': 'allow_4_card_hand'}
    ),
]