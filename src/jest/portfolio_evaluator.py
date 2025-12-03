from collections import Counter
from src.config.game_config import SCORING_TABLE
from src.core.poker_engine import find_best_hand, get_detailed_hand_value

class PortfolioEvaluator:
    def __init__(self):
        self.scoring_table = SCORING_TABLE

    def evaluate_collection(self, cards):
        """
        Greedily evaluates a collection of cards to maximize score.
        Returns: (total_score, breakdown_list)
        """
        collection = list(cards) # Copy to avoid modifying original
        total_score = 0
        breakdown = []
        
        # Sort collection for easier processing (by rank then suit)
        # We need a way to sort Card objects. Assuming they have rank/suit attributes.
        # For now, we'll just process.

        while len(collection) > 0:
            best_hand_name = None
            best_hand_score = 0
            best_hand_cards = []
            
            # 1. Check for Meta-Hands (N-of-a-Kind, Crimson Tide)
            # These take priority if they score higher than standard hands
            
            # Check N-of-a-Kind (8, 7, 6, 5)
            n_kind_result = self._check_n_of_a_kind(collection)
            if n_kind_result:
                name, score, used_cards = n_kind_result
                if score > best_hand_score:
                    best_hand_name = name
                    best_hand_score = score
                    best_hand_cards = used_cards
            
            # Check Crimson Tide (Flush 10+)
            crimson_result = self._check_crimson_tide(collection)
            if crimson_result:
                name, score, used_cards = crimson_result
                if score > best_hand_score:
                    best_hand_name = name
                    best_hand_score = score
                    best_hand_cards = used_cards

            # 2. Check Standard Poker Hands (Royal Flush down to Pair)
            # We use the poker_engine for this, but we need to be careful.
            # find_best_hand takes 5-7 cards usually. Here we might have 20.
            # We need to find the BEST 5-card hand in the whole collection.
            # Iterating all combinations of 5 from 20 is C(20,5) = 15,504. Doable.
            
            # However, we can try to optimize. 
            # For now, let's try to find standard hands if no Meta-Hand was found 
            # OR if the standard hand scores higher (e.g. Royal Flush > 5-of-a-kind? 800 < 1000. No.)
            # Meta hands generally score higher.
            
            if not best_hand_name:
                # Try to find standard poker hands
                std_result = self._find_best_standard_hand(collection)
                if std_result:
                    name, score, used_cards = std_result
                    if score > best_hand_score:
                        best_hand_name = name
                        best_hand_score = score
                        best_hand_cards = used_cards
            
            # 3. If nothing found (not even High Card?), break
            # High Card should always be found if cards exist.
            if not best_hand_name:
                # Should be High Card
                if collection:
                    # Just take the highest card
                    # We need a rank value map
                    # For now, let's just pop one and call it High Card
                    card = collection[0] # Placeholder logic
                    best_hand_name = "HIGH_CARD"
                    best_hand_score = self.scoring_table["HIGH_CARD"]
                    best_hand_cards = [card]
                else:
                    break

            # Execute the move
            total_score += best_hand_score
            breakdown.append({
                "hand": best_hand_name,
                "score": best_hand_score,
                "cards": [str(c) for c in best_hand_cards]
            })
            
            # Remove used cards
            for card in best_hand_cards:
                if card in collection:
                    collection.remove(card)
                else:
                    # Should not happen
                    pass
                    
        return total_score, breakdown

    def _check_n_of_a_kind(self, collection):
        # Count ranks
        rank_counts = Counter(card.rank for card in collection)
        
        # Check 8, 7, 6, 5
        for n, name in [(8, "JEST_8_KIND"), (7, "7_KIND"), (6, "6_KIND"), (5, "5_KIND")]:
            for rank, count in rank_counts.items():
                if count >= n:
                    # Found it!
                    score = self.scoring_table.get(name, 0)
                    # Get n cards of this rank
                    used_cards = [c for c in collection if c.rank == rank][:n]
                    return name, score, used_cards
        return None

    def _check_crimson_tide(self, collection):
        # Flush 10+
        suit_counts = Counter(card.suit for card in collection)
        for suit, count in suit_counts.items():
            if count >= 10:
                score = self.scoring_table.get("CRIMSON_TIDE", 2000)
                used_cards = [c for c in collection if c.suit == suit][:10]
                return "CRIMSON_TIDE", score, used_cards
        return None

    def _find_best_standard_hand(self, collection):
        # Handle small collections (< 5 cards) separately
        if len(collection) < 5:
            return self._find_small_hand(collection)
        
        # This is tricky with a large collection.
        # We can use find_best_hand but it expects <= 7 cards usually for performance.
        # But we need to find the best 5-card hand from N cards.
        
        # Optimization: Group by Flush and Straight possibilities first?
        # Or just use the engine if N is small enough.
        # In Jest, collection is ~10-15 cards max usually?
        # 5 hands * 2 cards = 10 cards (if you win all).
        # Plus board picks? Winner gets 2. 5 * 2 = 10.
        # Max collection ~20 cards.
        # C(20, 5) is fine.
        
        # Actually, find_best_hand in poker_engine might not support > 7 cards efficiently
        # if it iterates combinations.
        # Let's check poker_engine.py... it uses itertools.combinations.
        # So passing 20 cards to it will be slow but maybe acceptable for a prototype.
        
        # However, we need to return the specific cards used.
        # find_best_hand returns (type, rank, best_5_cards).
        
        # We need to map the "type" string (e.g. "Royal Flush") to SCORING_TABLE keys.
        # SCORING_TABLE keys: ROYAL_FLUSH, STRAIGHT_FLUSH, QUADS, FULL_HOUSE, FLUSH, STRAIGHT, TRIPS, TWO_PAIR, PAIR, HIGH_CARD
        # Engine returns: "Royal Flush", "Straight Flush", "Four of a Kind", "Full House", "Flush", "Straight", "Three of a Kind", "Two Pair", "Pair", "High Card"
        
        # Mapping:
        name_map = {
            "Royal Flush": "ROYAL_FLUSH",
            "Straight Flush": "STRAIGHT_FLUSH",
            "Four of a kind": "QUADS",
            "Full House": "FULL_HOUSE",
            "Flush": "FLUSH",
            "Straight": "STRAIGHT",
            "Three of a Kind": "TRIPS",
            "Two Pair": "TWO_PAIR",
            "Pair": "PAIR",
            "High Card": "HIGH_CARD"
        }
        
        # If collection is large, we might want to limit the search or implement custom logic.
        # For Phase 3, let's try passing it to find_best_hand and see if it chokes.
        # If N > 9, find_best_hand might be too slow if it does C(N,5).
        
        # Let's implement a simplified search or just rely on the engine for now.
        # Actually, we can just look for specific hands in order of value.
        
        # For now, let's try to use the engine but maybe limit the input if needed.
        # Or better, just implement basic checks for Quads, Trips, Pairs which are easy.
        # Flushes are easy (check suit counts).
        # Straights are harder.
        
        # Let's use find_best_hand but be aware of performance.
        # If len(collection) > 9, we might need a heuristic.
        
        # Wait, find_best_hand returns the best 5 card hand.
        # If we have 20 cards, we want the best 5.
        
        try:
            best_hand_type, score_val, best_cards = find_best_hand(collection)
            # best_cards is a tuple/list of Card objects
            
            sc_key = name_map.get(best_hand_type)
            if sc_key:
                score = self.scoring_table.get(sc_key, 0)
                # Extract only the cards that make up the hand (no kickers)
                actual_hand_cards = self._extract_hand_cards(best_cards, best_hand_type)
                return sc_key, score, actual_hand_cards
        except Exception as e:
            print(f"Error finding standard hand: {e}")
            return None
            
        return None

    def _find_small_hand(self, collection):
        """Handle collections with < 5 cards"""
        if len(collection) == 0:
            return None
        
        rank_counts = Counter(card.rank for card in collection)
        
        # Check for Quads (4)
        for rank, count in rank_counts.items():
            if count == 4:
                cards = [c for c in collection if c.rank == rank]
                return "QUADS", self.scoring_table.get("QUADS", 400), cards
        
        # Check for Trips (3)
        for rank, count in rank_counts.items():
            if count == 3:
                cards = [c for c in collection if c.rank == rank]
                return "TRIPS", self.scoring_table.get("TRIPS", 100), cards
        
        # Check for Pair (2)
        for rank, count in rank_counts.items():
            if count == 2:
                cards = [c for c in collection if c.rank == rank]
                return "PAIR", self.scoring_table.get("PAIR", 20), cards
        
        # High Card
        return "HIGH_CARD", self.scoring_table.get("HIGH_CARD", 5), [collection[0]]

    def _extract_hand_cards(self, five_cards, hand_type):
        """
        Extract only the cards that make up the hand, excluding kickers.
        For example, Two Pair returns 4 cards, not 5.
        """
        if hand_type == "Two Pair":
            # Find the two pairs (4 cards total)
            rank_counts = Counter(card.rank for card in five_cards)
            pairs = [rank for rank, count in rank_counts.items() if count == 2]
            return [card for card in five_cards if card.rank in pairs]
        
        elif hand_type == "Pair":
            # Find the pair (2 cards)
            rank_counts = Counter(card.rank for card in five_cards)
            pair_rank = [rank for rank, count in rank_counts.items() if count == 2][0]
            return [card for card in five_cards if card.rank == pair_rank]
        
        elif hand_type == "Three of a Kind":
            # Find the trips (3 cards)
            rank_counts = Counter(card.rank for card in five_cards)
            trips_rank = [rank for rank, count in rank_counts.items() if count == 3][0]
            return [card for card in five_cards if card.rank == trips_rank]
        
        elif hand_type == "Four of a kind":
            # Find the quads (4 cards)
            rank_counts = Counter(card.rank for card in five_cards)
            quads_rank = [rank for rank, count in rank_counts.items() if count == 4][0]
            return [card for card in five_cards if card.rank == quads_rank]
        
        elif hand_type == "Full House":
            # All 5 cards are part of the hand
            return list(five_cards)
        
        elif hand_type in ["Flush", "Straight", "Straight Flush", "Royal Flush"]:
            # All 5 cards are part of the hand
            return list(five_cards)
        
        elif hand_type == "High Card":
            # Just the highest card
            return [five_cards[0]] if five_cards else []
        
        else:
            # Default: return all 5
            return list(five_cards)

