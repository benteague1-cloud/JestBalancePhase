from src.core.definitions import Card

def handle_boost(current_rank, hand_type, best_hand, player_cards, params):
    """
    Handles simple, unconditional rank boosts.
    (Now accepts player_cards, but doesn't use it)
    Returns: (float, str) - (possibly modified rank, original hand_type)
    """
    target = params.get('target_hand')
    
    # Check if target is a list (e.g. ['Flush', '4-Card Flush'])
    if isinstance(target, list):
        if hand_type in target:
            return current_rank + params.get('modifier', 0), hand_type
    # Check if target is a single string
    elif target == hand_type:
        return current_rank + params.get('modifier', 0), hand_type
        
    return current_rank, hand_type

def handle_conditional_boost(current_rank, hand_type, best_hand, player_cards, params):
    """
    Handles boosts that depend on a specific card being in the best 5-card hand.
    (Now accepts player_cards, but doesn't use it)
    Returns: (float, str) - (possibly modified rank, original hand_type)
    """
    required_card = params.get('condition_card')
    
    # This effect specifically checks the FINAL hand
    if required_card and required_card in best_hand:
        return current_rank + params.get('modifier', 0), hand_type
    return current_rank, hand_type

def handle_hand_promotion(current_rank, hand_type, best_hand, player_cards, params):
    """
    Handles conditional hand type promotion.
    (Now accepts player_cards, but doesn't use it)
    If conditions are met, returns a new rank and a new hand type name.
    Returns: (float, str) - (promoted rank/original rank, promoted name/original hand_type)
    """
    target_rank = params.get('target_rank')
    required_count = params.get('required_count', 0)
    
    if not target_rank or not best_hand:
        return current_rank, hand_type

    # Count the cards of the target rank in the best hand
    count = 0
    for card in best_hand:
        if card.rank == target_rank:
            count += 1
            
    if count >= required_count:
        # Condition met! Promote the hand.
        return params.get('promoted_rank', current_rank), params.get('promoted_name', hand_type)
    
    # Condition not met, return original values
    return current_rank, hand_type

def handle_rank_conditional_boost(current_rank, hand_type, best_hand, player_cards, params):
    """
    Handles boosts that depend on a specific RANK being in the 7-CARD POOL.
    Returns: (float, str) - (possibly modified rank, original hand_type)
    """
    target_rank = params.get('target_rank')
    
    # We check the full player_cards pool, not just the best_hand
    if not target_rank or not player_cards:
        return current_rank, hand_type

    # Check if any card in the player_cards (7-card pool) matches the target rank
    for card in player_cards:
        if card.rank == target_rank:
            # Condition met! Apply modifier.
            return current_rank + params.get('modifier', 0), hand_type
    
    # Condition not met
    return current_rank, hand_type

# The central registry of all possible effects
JOKER_EFFECTS = {
    'boost': handle_boost,
    'conditional_boost': handle_conditional_boost, # Restored
    'hand_promotion': handle_hand_promotion,
    'rank_conditional_boost': handle_rank_conditional_boost,
}

