from itertools import combinations
from src.core.definitions import Card

# =====================================================================
# =================== POKER ENGINE CONSTANTS ==========================
# =====================================================================

# Global rank values for all card/hand comparisons
RANK_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, 
    "10": 10, "Jack": 11, "Queen": 12, "King": 13, "Ace": 14
}

# Global suit values for tie-breaking
SUIT_VALUES = {"Diamonds": 1, "Clubs": 2, "Hearts": 3, "Spades": 4}

# =====================================================================
# =================== STANDARD 5-CARD HAND LOGIC ======================
# =====================================================================

def count_ranks(cards):
    rank_counts = {}
    for card in cards:
        if card.rank in rank_counts: rank_counts[card.rank] += 1
        else: rank_counts[card.rank] = 1
    return rank_counts  

def count_suits(cards):
    suit_counts = {}
    for card in cards:
        if card.suit in suit_counts: suit_counts[card.suit] += 1
        else: suit_counts[card.suit] = 1
    return suit_counts
    
def find_best_hand(card_pool, context={}):
    """
    Finds the best 5-card hand from a 7-card pool, respecting global rules.

    Args:
        card_pool (list): A list of 7 Card objects.
        context (dict): A dictionary of global rules, e.g.,
                        {'negated_hands': ['Straight']}

    Returns:
        tuple: (hand_type, hand_rank, best_hand_cards)
    """
    
    # Get the list of hands to ignore from the context
    negated_hands = context.get('negated_hands', [])
    
    if not card_pool or len(card_pool) < 5:
        return "Invalid Hand", 0, []

    all_possible_hands = []

    # 1. Find all 5-card combinations and evaluate them
    #    There are (7 choose 5) = 21 combinations, which is very fast to sort.
    for five_cards_tuple in combinations(card_pool, 5):
        five_cards_list = list(five_cards_tuple)
        hand_type, hand_rank = describe_hand(five_cards_list)
        
        # Get detailed values for tie-breaking
        _, primary_val, kickers = get_detailed_hand_value(five_cards_list)
        
        # Store everything needed for sorting
        all_possible_hands.append(
            # (Rank, Primary, Kickers, Type, Cards)
            (hand_rank, primary_val, kickers, hand_type, five_cards_list)
        )

    # 2. Sort all found hands from best to worst
    # This sort is by rank, then primary value, then kickers
    all_possible_hands.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)

    # 3. Iterate and find the best hand that is NOT negated
    for (hand_rank, _, _, hand_type, cards_list) in all_possible_hands:
        if hand_type not in negated_hands:
            # This is the best valid hand.
            return hand_type, hand_rank, cards_list

    # 4. If all hands were negated (or no hands were found), return the best
    #    available "High Card" (which will be the last item after sorting)
    #    or a default if the list is somehow empty.
    if all_possible_hands:
        # The lowest-ranked hand is the fallback
        default_hand = all_possible_hands[-1] 
        return default_hand[3], default_hand[0], default_hand[4]
    
    # Fallback in case of empty pool (shouldn't happen with >5 cards)
    return "High Card", 2, []


def describe_hand(cards):
    if len(cards) != 5: return "Invalid Hand", 0
    is_flush = has_flush(cards)
    is_straight = has_straight(cards)
    if is_flush and is_straight: return "Straight Flush", 10
    rank_counts = count_ranks(cards)
    counts = sorted(rank_counts.values(), reverse=True)
    if counts[0] == 4: return "Four of a kind", 9
    if counts == [3, 2]: return "Full House", 8
    if is_flush: return "Flush", 7
    if is_straight: return "Straight", 6
    if counts[0] == 3: return "Three of a kind", 5
    if counts == [2, 2, 1]: return "Two Pair", 4
    if counts[0] == 2: return "Pair", 3
    return "High Card", 2

def has_flush(cards):
    if not cards or len(cards) < 5: return False
    first_suit = cards[0].suit
    return all(card.suit == first_suit for card in cards)

def has_straight(cards):
    unique_values = sorted(list(set(RANK_VALUES[card.rank] for card in cards)))
    if len(unique_values) < 5: return False
    # Ace-low straight (A-2-3-4-5)
    if unique_values == [2, 3, 4, 5, 14]: return True
    # Standard straights
    for i in range(len(unique_values) - 4):
        is_consecutive = True
        for j in range(4):
            if unique_values[i+j+1] - unique_values[i+j] != 1:
                is_consecutive = False
                break
        if is_consecutive: return True
    return False

def get_detailed_hand_value(cards):
    if not cards or len(cards) != 5: return 0, 0, []
    
    _, hand_rank = describe_hand(cards)
    card_values = sorted([RANK_VALUES[card.rank] for card in cards], reverse=True)
    rank_counts = {val: card_values.count(val) for val in set(card_values)}
    primary_value, kicker_values = 0, []
    
    if hand_rank in [10, 6]: # Straight Flush, Straight
        # Handle Ace-low straight (A-2-3-4-5) which has a primary value of 5
        primary_value = 5 if card_values == [14, 5, 4, 3, 2] else max(card_values)
        kicker_values = card_values # Store all 5 for tie-breaking
    elif hand_rank == 7: # Flush
        primary_value = max(card_values)
        kicker_values = card_values # All 5 cards are kickers
    elif hand_rank == 9: # Four of a kind
        primary_value = [r for r, c in rank_counts.items() if c == 4][0]
        kicker_values = [r for r, c in rank_counts.items() if c == 1]
    elif hand_rank == 8: # Full House
        primary_value = [r for r, c in rank_counts.items() if c == 3][0]
        kicker_values = [r for r, c in rank_counts.items() if c == 2]
    elif hand_rank == 5: # Three of a kind
        primary_value = [r for r, c in rank_counts.items() if c == 3][0]
        kicker_values = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
    elif hand_rank == 4: # Two Pair
        pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
        primary_value = pairs[0] * 100 + pairs[1] # Store both pairs, e.g. 1413 for A,K
        kicker_values = [r for r, c in rank_counts.items() if c == 1]
    elif hand_rank == 3: # Pair
        primary_value = [r for r, c in rank_counts.items() if c == 2][0]
        kicker_values = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
    else: # High Card
        primary_value = card_values[0]
        kicker_values = card_values[1:5]
        
    return hand_rank, primary_value, kicker_values

# =====================================================================
# =================== NEW 4-CARD BOUQUET LOGIC ========================
# =====================================================================

def find_best_bouquet(card_pool):
    """
    Finds the best 4-card "Bouquet" hand from a 7-card pool.
    
    Returns:
        tuple: (rank, type, best_cards, primary_val, rank_kickers, suit_kickers)
        Returns a (0, "High Card", [], 0, [], []) tuple if no valid Bouquet is found.
    """
    if not card_pool or len(card_pool) < 4:
        return 0, "High Card", [], 0, [], []

    best_bouquet_data = None 

    for four_cards_tuple in combinations(card_pool, 4):
        four_cards = list(four_cards_tuple)
        
        suits_in_hand = {card.suit for card in four_cards}
        
        # 1. Check Base Requirement: 4 different suits
        if len(suits_in_hand) == 4:
            face_ace_count = 0
            card_ranks_4 = [] # The 4 ranks of the bouquet cards
            
            for card in four_cards:
                rank_val = RANK_VALUES[card.rank]
                card_ranks_4.append(rank_val)
                if rank_val >= 11: # Jack, Queen, King, or Ace
                    face_ace_count += 1
            
            # 2. Check Requirement: At least 1 Face/Ace card
            if face_ace_count > 0:
                # 3. Determine Tier and Rank
                tier = face_ace_count # 1, 2, 3, or 4
                
                # (MODIFIED v1.12 - Rebalanced Rankings based on 100k Sim)
                # Rarity: B (2.99%) < A (2.11%) < C (1.63%) < D (0.29%)
                # Rankings:
                # - Bouquet B (Tier 2): 7.2 (Beats Flush)
                # - Bouquet A (Tier 1): 8.2 (Beats Full House)
                # - Bouquet C (Tier 3): 8.4 (Beats A)
                # - Bouquet D (Tier 4): 8.6 (Beats C)
                
                if tier == 2:   # Bouquet B (Most Common)
                    hand_rank = 7.2
                elif tier == 1: # Bouquet A
                    hand_rank = 8.2
                elif tier == 3: # Bouquet C
                    hand_rank = 8.4
                elif tier == 4: # Bouquet D (Rarest)
                    hand_rank = 8.6
                else:
                    hand_rank = 5.0 + (tier * 0.2)

                hand_type = f"Bouquet {chr(64 + tier)}" # A, B, C, D
                
                # 4. Determine Tie-breakers
                card_ranks_4.sort(reverse=True)
                
                # === BUG FIX 3: Calculate Primary_Value as a sortable integer ===
                # This makes {A,K,Q,5} -> 14131205
                # This makes {A,K,J,8} -> 14131108
                primary_val = (card_ranks_4[0] * 1000000) + \
                              (card_ranks_4[1] * 10000) + \
                              (card_ranks_4[2] * 100) + \
                               card_ranks_4[3]
                # === END BUG FIX 3 ===

                # The 4 bouquet cards are the primary kickers
                bouquet_rank_kickers = card_ranks_4
                
                # The 5th kicker is separate
                remaining_cards = [card for card in card_pool if card not in four_cards]
                fifth_kicker_rank = 0
                fifth_kicker_suit = 0
                if remaining_cards:
                    # Find the best 5th card (by rank, then suit)
                    best_kicker_card = max(remaining_cards, key=lambda c: (RANK_VALUES[c.rank], SUIT_VALUES[c.suit]))
                    fifth_kicker_rank = RANK_VALUES[best_kicker_card.rank]
                    fifth_kicker_suit = SUIT_VALUES[best_kicker_card.suit]

                # Create the full 5-card-equivalent suit kicker list
                kicker_tuples = []
                for card in four_cards:
                    kicker_tuples.append((RANK_VALUES[card.rank], SUIT_VALUES[card.suit]))
                if remaining_cards:
                     kicker_tuples.append((fifth_kicker_rank, fifth_kicker_suit))
                
                kicker_tuples.sort(key=lambda x: (x[0], x[1]), reverse=True)
                full_suit_kickers = [s for r, s in kicker_tuples]

                
                # 5. Compare with best_bouquet found so far
                current_bouquet_data = (
                    hand_rank,          # 0: e.g., 5.6
                    hand_type,          # 1: e.g., "Bouquet C"
                    four_cards,         # 2: [Card, Card, ...]
                    primary_val,        # 3: e.g., 14131205
                    bouquet_rank_kickers, # 4: e.g., [14, 13, 12, 5]
                    fifth_kicker_rank,  # 5: e.g., 11
                    full_suit_kickers   # 6: e.g., [4, 4, 3, 2, 1]
                )

                if best_bouquet_data is None:
                    best_bouquet_data = current_bouquet_data
                else:
                    # Compare by: 1. Rank, 2. Primary_Value (now correct), 3. 5th kicker, 4. suit kickers
                    current_key = (current_bouquet_data[0], current_bouquet_data[3], current_bouquet_data[5], current_bouquet_data[6])
                    best_key = (best_bouquet_data[0], best_bouquet_data[3], best_bouquet_data[5], best_bouquet_data[6])
                    
                    if current_key > best_key:
                        best_bouquet_data = current_bouquet_data

    if best_bouquet_data:
        # Unpack for the return signature
        (rank, type, cards, primary, b_kickers, f_kicker, s_kickers) = best_bouquet_data
        # The final "rank_kickers" passed to game_logic must include all 5
        final_rank_kickers = b_kickers + [f_kicker]
        return rank, type, cards, primary, final_rank_kickers, s_kickers
    else:
        # No valid Bouquet was found
        return 0, "High Card", [], 0, [], []


# =====================================================================
# ================= (NEW) 4-CARD "FREDDY" LOGIC =======================
# =====================================================================

def has_4_flush(cards):
    """(NEW) Checks for a 4-card flush."""
    if not cards or len(cards) < 4: return False
    
    # Count suits
    suit_counts = {}
    for card in cards:
        if card.suit in suit_counts: suit_counts[card.suit] += 1
        else: suit_counts[card.suit] = 1
    
    # Check if any suit has 4 or more
    for count in suit_counts.values():
        if count >= 4:
            return True
    return False

def has_4_straight(cards):
    """(NEW) Checks for a 4-card straight."""
    unique_values = sorted(list(set(RANK_VALUES[card.rank] for card in cards)))
    if len(unique_values) < 4: return False
    
    # Ace-low straight (A-2-3-4)
    if all(x in unique_values for x in [14, 2, 3, 4]): return True
    
    # Standard straights
    for i in range(len(unique_values) - 3):
        is_consecutive = True
        for j in range(3):
            if unique_values[i+j+1] - unique_values[i+j] != 1:
                is_consecutive = False
                break
        if is_consecutive: return True
    return False

def describe_4_card_hand(cards):
    """
    (NEW) Describes a 4-card hand using our new ranking system.
    Only checks for SF, Flush, and Straight.
    
    (MODIFIED v1.4 - CRITICAL FIX)
    Now calls the correct has_4_flush and has_4_straight helpers.
    """
    if len(cards) != 4: return "Invalid 4-Card Hand", 0
    
    is_flush = has_4_flush(cards) # FIX: Was has_flush
    is_straight = has_4_straight(cards) # FIX: Was has_straight
    
    # Note: We must check for 4-card versions
    if is_flush and is_straight: return "4-Card Straight Flush", 9.5
    if is_flush: return "4-Card Flush", 6.5
    if is_straight: return "4-Card Straight", 5.5
    
    return "Invalid 4-Card Hand", 0

def get_detailed_4_card_value(cards):
    """
    (NEW) Gets kickers for a 4-card hand.
    Since we only care about Straights and Flushes, we just sort the 4 cards.
    """
    card_values = sorted([RANK_VALUES[card.rank] for card in cards], reverse=True)
    kicker_values = card_values
    
    # Handle Ace-low straight (A-2-3-4) which has a primary value of 4
    primary_int = 4 if card_values == [14, 4, 3, 2] else card_values[0]
    
    # Create the same 8-digit primary value as Bouquet for sorting
    primary_int = (card_values[0] * 1000000) + \
                  (card_values[1] * 10000) + \
                  (card_values[2] * 100) + \
                   card_values[3]
                   
    return primary_int, kicker_values

def find_best_4_card_hand(card_pool, context={}):
    """
    (NEW) Freddy's main function.
    Finds the best 4-card "Freddy" hand (Flush, Straight, SF) from a 7-card pool.
    
    (MODIFIED v1.3) Now correctly respects the game context for negated hands.
    
    Returns:
        tuple: (rank, type, best_cards, primary_val, rank_kickers, suit_kickers)
        Returns a (0, "High Card", [], 0, [], []) tuple if no valid hand is found.
    """
    
    # Get the list of hands to ignore from the context
    negated_hands = context.get('negated_hands', [])
    
    if not card_pool or len(card_pool) < 4:
        return 0, "High Card", [], 0, [], []

    best_hand_data = None # (rank, type, cards, primary_int, rank_kickers, suit_kickers)

    for four_cards_tuple in combinations(card_pool, 4):
        four_cards = list(four_cards_tuple)
        
        # 1. Check for 4-card hands
        hand_type, hand_rank = describe_4_card_hand(four_cards)
        
        if hand_rank > 0: # If it's a valid 4-card hand
            
            # 2. Get Tie-breakers
            primary_val, rank_kickers = get_detailed_4_card_value(four_cards)
            
            # 3. Get Suit Kickers
            kicker_tuples = []
            for card in four_cards:
                kicker_tuples.append((RANK_VALUES[card.rank], SUIT_VALUES[card.suit]))
            kicker_tuples.sort(key=lambda x: (x[0], x[1]), reverse=True)
            suit_kickers = [s for r, s in kicker_tuples]
            
            # 4. Compare with best_hand found so far
            current_hand_data = (
                hand_rank,      # 0: e.g., 6.5
                hand_type,      # 1: e.g., "4-Card Flush"
                four_cards,     # 2: [Card, Card, ...]
                primary_val,    # 3: e.g., 14131210
                rank_kickers,   # 4: e.g., [14, 13, 12, 10]
                suit_kickers    # 5: e.g., [4, 3, 2, 1]
            )
            
            if best_hand_data is None:
                best_hand_data = current_hand_data
            else:
                # Compare by: 1. Rank, 2. Primary_Value, 3. Suit Kickers
                current_key = (current_hand_data[0], current_hand_data[3], current_hand_data[5])
                best_key = (best_hand_data[0], best_hand_data[3], best_hand_data[5])
                
                if current_key > best_key:
                    best_hand_data = current_hand_data

    if best_hand_data:
        # (MODIFIED v1.3) Check if the best hand found is negated.
        # This logic is now correct.
        best_type = best_hand_data[1] # e.g., "4-Card Straight"
        is_negated = False
        
        if best_type == "4-Card Straight" and "Straight" in negated_hands:
             is_negated = True
        elif best_type == "4-Card Flush" and "Flush" in negated_hands:
             is_negated = True
        elif best_type == "4-Card Straight Flush" and "Straight Flush" in negated_hands:
             is_negated = True
        
        if not is_negated:
            # This hand is valid, return it.
            # Unpack for the return signature
            (rank, type, cards, primary, r_kickers, s_kickers) = best_hand_data
            return rank, type, cards, primary, r_kickers, s_kickers

    # No valid 4-card hand was found (or it was negated)
    return 0, "High Card", [], 0, [], []