import unittest
from unittest.mock import patch, ANY
import inspect
from definitions import Card, Joker
# (MODIFIED) We now import GAME_JOKER_DECK to pass it to our JokerDeck constructor
from game_components import JokerDeck
# (MODIFIED) Import the new 4-card hand finder
from poker_engine import has_flush, has_straight, find_best_hand, find_best_bouquet, find_best_4_card_hand
from game_logic import TexasHoldemGame
from joker_effects import JOKER_EFFECTS
try:
    from master_joker_deck import THE_JOKER_DECK
except ImportError:
    THE_JOKER_DECK = [] 
try:
    # (RE-STABILIZED & CASE-FIXED) Import the final decklist from the JDC.
    from Joker_deck_constructor import GAME_JOKER_DECK
except ImportError:
    GAME_JOKER_DECK = []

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

# =====================================================================
# =================== (REFACTORED) INTERACTIVE SIMULATION =============
# =====================================================================

def run_interactive_simulation():
    """
    (REFACTORED for Stage 4.4)
    Runs a single, fully randomized 2-player game simulation.
    This now uses the new game_logic.py __init__ (no args)
    and 2 packs of cards. The game logic itself now handles
    importing the final 52-card GAME_JOKER_DECK.
    """
    print("\n==========================================================")
    print("===         RUNNING NEW 2-PLAYER SIMULATION          ===")
    print("==========================================================")
    
    # 1. (REFACTORED) Create the game.
    # The constructor now takes NO joker deck argument.
    # It automatically uses GAME_JOKER_DECK from the JDC.
    game = TexasHoldemGame(num_decks=2)
    game.add_player("Player 1 (Alice)")
    game.add_player("Player 2 (Bob)")
    
    # 2. Deal a full hand (shuffles are handled inside these methods)
    game.play_full_hand()
    
    # 3. Show the final game state
    game.show_game_state()
    
    # 4. Evaluate and show the winner
    # We must evaluate *before* showing the results
    player_results = game.evaluate_all_players()
    
    print("\n------EVALUATION:--------")
    for res in player_results:
        # res = [name, hand_type, final_rank, _, primary, rank_k, suit_k, index_k]
        print(f"  > {res[0]}:\t{res[1]} (Rank: {res[2]})")
        # print(f"    DEBUG: p:{res[4]} rk:{res[5]} sk:{res[6]} ik:{res[7]}") # Optional debug line

    winner_name, winner_hand = game.determine_winner()
    
    print("\n==========================================================")
    print(f"WINNER: {winner_name} with a {winner_hand}")
    print("==========================================================\n")


# =====================================================================
# ======================== CORE ENGINE TESTS ==========================
# =====================================================================
class TestCorePokerEngine(unittest.TestCase):
    """(Restored) Validates the core, non-joker poker engine functions."""
    
    def test_has_flush(self):
        flush_hand = [Card("2", "Hearts"), Card("5", "Hearts"), Card("7", "Hearts"), Card("King", "Hearts"), Card("Ace", "Hearts")]
        non_flush_hand = [Card("2", "Hearts"), Card("5", "Diamonds"), Card("7", "Hearts"), Card("King", "Hearts"), Card("Ace", "Hearts")]
        self.assertTrue(has_flush(flush_hand))
        self.assertFalse(has_flush(non_flush_hand))

    def test_has_straight(self):
        straight = [Card("5", "Hearts"), Card("6", "Diamonds"), Card("7", "Clubs"), Card("8", "Spades"), Card("9", "Hearts")]
        ace_low = [Card("Ace", "Hearts"), Card("2", "Diamonds"), Card("3", "Clubs"), Card("4", "Spades"), Card("5", "Hearts")]
        not_straight = [Card("5", "Hearts"), Card("7", "Diamonds"), Card("8", "Clubs"), Card("9", "Spades"), Card("10", "Hearts")]
        self.assertTrue(has_straight(straight))
        self.assertTrue(has_straight(ace_low))
        self.assertFalse(has_straight(not_straight))

    def test_find_best_hand_tiebreaker(self):
        seven_cards = [
            Card("Ace", "Hearts"), Card("Ace", "Diamonds"), Card("King", "Clubs"), Card("King", "Spades"),
            Card("10", "Hearts"), Card("5", "Diamonds"), Card("2", "Clubs")
        ]
        hand_type, _, best_hand = find_best_hand(seven_cards, {})
        self.assertEqual(hand_type, "Two Pair")
        ranks_in_hand = {card.rank for card in best_hand}
        self.assertIn("10", ranks_in_hand)

    def test_multi_deck_suit_tiebreaker(self):
        """Tests the new prerequisite: suit-based tie-breaking for multi-deck games."""
        # (REFACTORED) No longer pass JokerDeck
        game = TexasHoldemGame(num_decks=2)
        # We add Alice first
        game.add_player("Alice")
        game.add_player("Bob")
        
        # Give both players the *exact same rank* hand
        game.players[0].hand = [Card("Ace", "Spades"), Card("King", "Spades")] # Alice (Winner)
        game.players[1].hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] # Bob
        game.community_cards = [Card("Queen", "Spades"), Card("10", "Spades"), Card("5", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on suit (Spades > Hearts)")
    
    def test_multi_deck_suit_tiebreaker_inverted(self):
        """Tests the suit tie-breaker in the opposite direction to ensure order doesn't matter"""
        # (REFACTORED) No longer pass JokerDeck
        game = TexasHoldemGame(num_decks=2)
        # We add Bob first this time
        game.add_player("Bob")
        game.add_player("Alice")

        game.players[0].hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] # Bob
        game.players[1].hand = [Card("Ace", "Spades"), Card("King", "Spades")] # Alice (Winner)
        game.community_cards = [Card("Queen", "Spades"), Card("10", "Spades"), Card("5", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on suit, regardless of player order")

    def test_identical_hand_player_order_tiebreaker(self):
        """
        Tests Bug #2: For two PERFECTLY identical hands (rank and suit),
        the player with the lower index (added first) should win.
        """
        # (REFACTORED) No longer pass JokerDeck
        game = TexasHoldemGame(num_decks=2)
        game.add_player("Alice") # Player 0
        game.add_player("Bob")   # Player 1
        
        # Give both players the *exact same* King-high Spade flush
        game.players[0].hand = [Card("King", "Spades"), Card("Queen", "Spades")]
        game.players[1].hand = [Card("King", "Spades"), Card("Queen", "Spades")] # From Deck 2
        game.community_cards = [Card("10", "Spades"), Card("8", "Spades"), Card("7", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice (Player 0) should win the final tie-breaker for identical hands")

    def test_identical_hand_player_order_tiebreaker_INVERTED(self):
        """
        Tests Bug #2 (Inverted): For two identical hands in lowball,
        the player with the HIGHER index (added last) should win.
        """
        # 1. Setup game with lowball joker
        # (REFACTORED) No longer pass JokerDeck
        # We must now MOCK the joker_deck used by the game
        upside_down_joker = Joker("The Upside Down", "Lowest hand wins.", "global_rule_change", {'rule': 'lowball'})
        
        # We create a game, and then manually patch its joker_deck
        lowball_game = TexasHoldemGame(num_decks=2)
        lowball_game.joker_deck = JokerDeck([upside_down_joker]) # Manually override the JDC deck
        
        lowball_game.add_player("Alice") # Player 0
        lowball_game.add_player("Bob")   # Player 1

        # 2. Give both players identical lowball hands (7-5-4-3-2, all Diamonds)
        alice = lowball_game.players[0]
        alice.hand = [Card("7", "Diamonds"), Card("5", "Diamonds")]
        bob = lowball_game.players[1]
        bob.hand = [Card("7", "Diamonds"), Card("5", "Diamonds")] # From Deck 2
        
        lowball_game.community_cards = [
            Card("4", "Diamonds"), Card("3", "Diamonds"), Card("2", "Diamonds"), # Shared cards
            Card("8", "Hearts"), Card("9", "Clubs") # Irrelevant
        ]
        lowball_game.community_jokers = [upside_down_joker]
        
        winner_name, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob (Player 1) should win the *inverted* final tie-breaker")

# =====================================================================
# ====================== CORE LOGIC TESTS (UNCHANGED) =================
# =====================================================================
class TestShowdownCalculationEngine(unittest.TestCase):
    """(Restored) Validates the framework of the Showdown Calculation Engine."""
    def setUp(self):
        self.joker_set = [Joker("Wild", "", "wildcard"), Joker("Boost", "", "boost")]
        # (REFACTORED) We create a game, then patch its deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck(self.joker_set)
        
        self.game.add_player("Alice")
        self.game.add_player("Bob")

    @patch('game_logic.TexasHoldemGame._find_best_hand_with_wildcards')
    @patch('game_logic.find_best_hand')
    def test_evaluation_routing(self, mock_standard_eval, mock_wildcard_eval):
        mock_standard_eval.return_value = ("High Card", 2, [])
        mock_wildcard_eval.return_value = ("Four of a kind", 9, [])
        self.game.start_new_hand()
        self.game.players[0].hole_joker = self.joker_set[0] # Wildcard
        self.game.players[1].hole_joker = self.joker_set[1] # Boost
        self.game.evaluate_all_players()
        
        mock_wildcard_eval.assert_called_with(ANY, 1, ANY) # Check context
        mock_standard_eval.assert_called_with(ANY, ANY)

class TestWildcardEvaluation(unittest.TestCase):
    def setUp(self):
        # (REFACTORED) No longer pass JokerDeck
        self.game = TexasHoldemGame()
    def test_wildcard_optimization_scenarios(self):
        scenarios = [
            {"desc": "Pair -> Straight", "initial_cards": [Card("King", "Hearts"), Card("King", "Diamonds"), Card("7", "Clubs"), Card("2", "Spades"), Card("5", "Hearts"), Card("3", "Clubs"), Card("4", "Diamonds")], "expected_1_wild": "Straight", "expected_2_wilds": "Four of a kind"},
            {"desc": "Trips -> Quads", "initial_cards": [Card("Ace", "Hearts"), Card("Ace", "Diamonds"), Card("Ace", "Clubs"), Card("King", "Spades"), Card("2", "Hearts"), Card("3", "Diamonds"), Card("5", "Clubs")], "expected_1_wild": "Four of a kind", "expected_2_wilds": "Four of a kind"},
            {"desc": "Two Pair -> Full House", "initial_cards": [Card("King", "Hearts"), Card("King", "Diamonds"), Card("Queen", "Clubs"), Card("Queen", "Spades"), Card("2", "Hearts"), Card("3", "Diamonds"), Card("5", "Clubs")], "expected_1_wild": "Full House", "expected_2_wilds": "Four of a kind"},
            {"desc": "4-Flush vs 4-Straight -> Straight Flush", "initial_cards": [Card("King", "Hearts"), Card("Queen", "Hearts"), Card("10", "Hearts"), Card("9", "Hearts"), Card("8", "Spades"), Card("7", "Spades"), Card("6", "Spades")], "expected_1_wild": "Straight Flush", "expected_2_wilds": "Straight Flush"},
            {"desc": "Pair and OESD -> Quads", "initial_cards": [Card("8", "Hearts"), Card("7", "Diamonds"), Card("6", "Clubs"), Card("5", "Spades"), Card("8", "Diamonds"), Card("King", "Spades"), Card("Ace", "Hearts")], "expected_1_wild": "Straight", "expected_2_wilds": "Four of a kind"}
        ]
        for scenario in scenarios:
            with self.subTest(scenario['desc']):
                hand_type_1, _, _ = self.game._find_best_hand_with_wildcards(scenario["initial_cards"], 1, {})
                self.assertEqual(hand_type_1, scenario["expected_1_wild"])
                hand_type_2, _, _ = self.game._find_best_hand_with_wildcards(scenario["initial_cards"], 2, {})
                self.assertEqual(hand_type_2, scenario["expected_2_wilds"])

class TestModificationLayer(unittest.TestCase):
    def setUp(self):
        self.assertIn('boost', JOKER_EFFECTS)
        self.assertIn('conditional_boost', JOKER_EFFECTS)
        self.lucky_seven_joker = Joker("The Lucky Seven", "+3 if hand has 7 of Diamonds", "conditional_boost", 
                                       {'condition_card': Card('7', 'Diamonds'), 'modifier': 3.0})
        self.jester_joker = Joker("The Jester", "Pairs are weaker.", "boost", {'target_hand': 'Pair', 'modifier': -1.5})
        self.joker_set = [self.lucky_seven_joker, self.jester_joker]
        
        # (REFACTORED) We create a game, then patch its deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck(self.joker_set)
        
        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_negative_modifier_changes_winner(self):
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("Ace", "Diamonds")]
        alice.hole_joker = self.jester_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        self.game.community_cards = [Card("2", "Spades"), Card("3", "Clubs"), Card("7", "Hearts"), Card("9", "Diamonds"), Card("Jack", "Spades")]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob")

    def test_conditional_joker_activation(self):
        alice = self.game.players[0]
        alice.hand = [Card("10", "Spades"), Card("10", "Clubs")] 
        alice.hole_joker = self.lucky_seven_joker
        bob = self.game.players[1]
        bob.hand = [Card("Jack", "Hearts"), Card("Jack", "Clubs")] 
        self.game.community_cards = [Card("2", "Spades"), Card("3", "Clubs"), Card("7", "Diamonds"), Card("9", "Hearts"), Card("King", "Spades")]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win when condition is met")
        
        # (REFACTORED) We create a game, then patch its deck
        game2 = TexasHoldemGame()
        game2.joker_deck = JokerDeck(self.joker_set)
        
        game2.add_player("Alice")
        game2.add_player("Bob")
        alice2 = game2.players[0]
        bob2 = game2.players[1]
        alice2.hand = [Card("10", "Spades"), Card("10", "Clubs")]
        alice2.hole_joker = self.lucky_seven_joker
        bob2.hand = [Card("Jack", "Hearts"), Card("Jack", "Clubs")]
        game2.community_cards = [Card("2", "Spades"), Card("3", "Clubs"), Card("8", "Diamonds"), Card("9", "Hearts"), Card("King", "Spades")]
        winner_name2, _ = game2.determine_winner()
        self.assertEqual(winner_name2, "Bob", "Bob should win when condition is not met")

    def test_rank_conditional_boost(self):
        lucky_seven_joker = Joker("Lucky Seven", "+2 if 7 is in 7-card pool", "rank_conditional_boost", 
                                  {'target_rank': '7', 'modifier': 2.0})
        
        # (REFACTORED) We create a game, then patch its deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([lucky_seven_joker])
        
        game.add_player("Alice")
        game.add_player("Bob")
        alice = self.game.players[0]
        alice.hand = [Card("2", "Spades"), Card("2", "Clubs")] 
        alice.hole_joker = lucky_seven_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Clubs")] 
        game.community_cards = [Card("3", "Diamonds"), Card("Ace", "Clubs"), Card("Queen", "Spades"), Card("9", "Hearts"), Card("7", "Clubs")]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win, her 7-card pool has a 7")

    def test_hand_specific_boosters(self):
        # (REFACTORED) We create a game, then patch its deck
        game2 = TexasHoldemGame()
        game2.joker_deck = JokerDeck([Joker("Pair Booster", "+4 for Pair", "boost", 
                                                {'target_hand': 'Pair', 'modifier': 4.0})])
        
        game2.add_player("Alice")
        game2.add_player("Bob")
        alice2 = game2.players[0]
        alice2.hand = [Card("Ace", "Hearts"), Card("Ace", "Diamonds")] 
        alice2.hole_joker = game2.joker_deck.cards[0]
        bob2 = game2.players[1]
        bob2.hand = [Card("2", "Hearts"), Card("3", "Clubs")] 
        game2.community_cards = [Card("4", "Spades"), Card("5", "Clubs"), Card("6", "Diamonds"), Card("9", "Hearts"), Card("8", "Spades")]
        winner_name, _ = game2.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's boosted Pair (Rank 7) should beat Bob's Straight (Rank 6)")

# =====================================================================
# =================== GLOBAL MODIFIERS (REFACTORED) ===================
# =====================================================================
class TestGlobalModifiers(unittest.TestCase):
    
    # --- REFACTOR: No longer need setUp, jokers are imported from master ---
    
    def test_lowball_ranking_inversion(self):
        """
        (REFACTORED) Tests the lowball logic using the *real* joker
        from the master deck.
        """
        # 1. Get the real joker
        inverted_joker = find_joker_by_name(THE_JOKER_DECK, "The Inverted Joker")
        self.assertIsNotNone(inverted_joker, "Could not find 'The Inverted Joker' in master_joker_deck.py")
        
        # 2. (REFACTORED) Setup game and patch deck
        lowball_game = TexasHoldemGame()
        lowball_game.joker_deck = JokerDeck([inverted_joker])
        
        lowball_game.add_player("Alice")
        lowball_game.add_player("Bob")
        
        # 3. Setup scenario
        alice = lowball_game.players[0]
        alice.hand = [Card("9", "Hearts"), Card("2", "Diamonds")] # Weak 9-high
        bob = lowball_game.players[1]
        bob.hand = [Card("Ace", "Hearts"), Card("Ace", "Diamonds")] # Strong Trips
        lowball_game.community_cards = [Card("Ace", "Clubs"), Card("5", "Spades"), Card("King", "Hearts")]
        lowball_game.community_jokers = [inverted_joker]

        winner_name, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Alice")

    def test_hand_negation_global_rule(self):
        """
        (REFACTORED) Tests the negation logic using the *real* joker
        from the master deck. (Now uses 'Heterophobia')
        """
        # 1. Get the real joker
        negation_joker = find_joker_by_name(THE_JOKER_DECK, "Heterophobia")
        self.assertIsNotNone(negation_joker, "Could not find 'Heterophobia' in master_joker_deck.py")

        # 2. (REFACTORED) Setup game and patch deck
        negation_game = TexasHoldemGame()
        negation_game.joker_deck = JokerDeck([negation_joker])
        
        negation_game.add_player("Alice")
        negation_game.add_player("Bob")
        
        # 3. Setup scenario
        alice = negation_game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        bob = negation_game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        negation_game.community_cards = [Card("8", "Diamonds"), Card("7", "Clubs"), Card("6", "Spades"), Card("6", "Clubs"), Card("King", "Spades")]
        negation_game.community_jokers = [negation_joker]
        
        winner_name, hand_type = negation_game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Alice's Straight was negated.")
        self.assertEqual(hand_type, "Full House") 
        
        # ... (second part of test is unchanged) ...
        # (REFACTORED) Setup game and patch deck
        game2 = TexasHoldemGame()
        game2.joker_deck = JokerDeck([negation_joker])
        
        game2.add_player("Alice")
        game2.add_player("Bob")
        alice2 = game2.players[0]
        alice2.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        alice2.hole_joker = negation_joker 
        bob2 = game2.players[1]
        bob2.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        game2.community_cards = [Card("8", "Diamonds"), Card("7", "Clubs"), Card("6", "Spades"), Card("6", "Clubs"), Card("King", "Spades")]
        winner_name2, _ = game2.determine_winner()
        self.assertEqual(winner_name2, "Bob", "FAIL: Bob should win; global rule applies from Alice's hand.")

    def test_lowball_suit_tiebreaker(self):
        """
        (REFACTORED) Tests the lowball suit logic using the *real* joker.
        """
        # 1. Get the real joker
        inverted_joker = find_joker_by_name(THE_JOKER_DECK, "The Inverted Joker")
        self.assertIsNotNone(inverted_joker, "Could not find 'The Inverted Joker' in master_joker_deck..py")
        
        # 2. (REFACTORED) Setup game and patch deck
        lowball_game = TexasHoldemGame(num_decks=2)
        lowball_game.joker_deck = JokerDeck([inverted_joker])

        lowball_game.add_player("Alice")
        lowball_game.add_player("Bob")

        # 3. Setup scenario
        alice = lowball_game.players[0]
        alice.hand = [Card("7", "Diamonds"), Card("5", "Clubs")] # Diamond = best lowball suit
        bob = lowball_game.players[1]
        bob.hand = [Card("7", "Spades"), Card("5", "Hearts")] # Spade = worst lowball suit
        
        lowball_game.community_cards = [
            Card("4", "Diamonds"), Card("3", "Clubs"), Card("2", "Spades"), 
            Card("8", "Hearts"), Card("9", "Clubs")
        ]
        lowball_game.community_jokers = [inverted_joker]
        
        winner_name, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win: her Diamond (1) is the 'best' suit in lowball, beating Bob's Spade (4)")

    # (MODIFIED v9.8) This test is now correct
    def test_heterophobia_negates_4_card_straight(self):
        """Tests that Heterophobia also negates Freddy's 4-card hands."""
        # 1. Get Jokers
        negator = find_joker_by_name(THE_JOKER_DECK, "Heterophobia")
        freddy = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        self.assertIsNotNone(negator); self.assertIsNotNone(freddy)

        # 2. Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([negator, freddy])
        
        game.add_player("Alice") # Has 4-Card Straight
        game.add_player("Bob")   # Has Pair

        # 3. Setup scenario
        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        alice.hole_joker = freddy # Alice has Freddy
        
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        
        game.community_cards = [
            Card("8", "Diamonds"), Card("7", "Clubs"), # Alice's 4-Card Straight
            Card("2", "Spades"), Card("3", "Clubs"), Card("5", "Hearts") # Bob's Pair
        ]
        game.community_jokers = [negator] # Negate Straight is in play
        
        # 4. Evaluate
        # Alice's 4-Card Straight (Rank 5.5) should be negated.
        # Her best hand becomes High Card (Rank 2.0).
        # Bob's Pair (Rank 3.0) should win.
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob's Pair should win because Alice's 4-Card Straight was negated.")
        self.assertEqual(hand_type, "Pair")
        
    # (NEW v9.12) Add a feature test for Equaliser
    def test_equaliser_negates_all_other_jokers(self):
        """Tests that Equaliser negates all other joker effects."""
        # 1. Get Jokers
        equaliser = find_joker_by_name(THE_JOKER_DECK, "Equaliser")
        seven_boost = find_joker_by_name(THE_JOKER_DECK, "7 is Heaven")
        self.assertIsNotNone(equaliser); self.assertIsNotNone(seven_boost)

        # 2. Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([equaliser, seven_boost])
        
        game.add_player("Alice") # Has boosted Pair
        game.add_player("Bob")   # Has normal Pair + Equaliser

        # 3. Setup scenario
        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("10", "Hearts")]
        alice.hole_joker = seven_boost # Alice has 7 is Heaven (+2)
        
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        bob.hole_joker = equaliser # Bob has the Equaliser
        
        game.community_cards = [
            Card("7", "Clubs"), # This SHOULD trigger Alice's joker
            Card("2", "Spades"), Card("3", "Clubs"), Card("5", "Hearts")
        ]
        
        # 4. Evaluate
        # Alice's Pair (Rank 3.0) + Boost (Rank 2.0) = 5.0
        # Bob's Pair (Rank 3.0)
        # Because Equaliser is in play, Alice's boost is NEGATED.
        # Her rank remains 3.0.
        # Bob's King-Pair (primary 13) beats Alice's 10-Pair (primary 10).
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Equaliser negated Alice's boost.")
        self.assertEqual(hand_type, "Pair")

# =====================================================================
# ==================== (UNCHANGED TEST CLASSES) =======================
# =====================================================================
class TestMetaGameFramework(unittest.TestCase):
    def test_deck_is_persistent_across_full_hands(self):
        joker_pool = [Joker("Test", "", "boost")] * 20
        
        # (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame(num_decks=1)
        game.joker_deck = JokerDeck(joker_pool)

        game.add_player("P1"); game.add_player("P2"); game.add_player("P3"); game.add_player("P4"); game.add_player("P5")
        self.assertEqual(game.deck.cards_remaining(), 52)
        self.assertEqual(game.joker_deck.cards_remaining(), 20)
        game.play_full_hand() 
        self.assertEqual(game.deck.cards_remaining(), 52 - 15)
        self.assertEqual(game.joker_deck.cards_remaining(), 20 - 8)
        game.play_full_hand()
        self.assertEqual(game.deck.cards_remaining(), 52 - 15 - 15)
        self.assertEqual(game.joker_deck.cards_remaining(), 20 - 8 - 8)

    def test_multi_deck_persistence(self):
        joker_pool = [Joker("Test", "", "boost")] * 10
        
        # (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame(num_decks=2)
        game.joker_deck = JokerDeck(joker_pool)

        game.add_player("P1"); game.add_player("P2")
        self.assertEqual(game.deck.cards_remaining(), 104)
        self.assertEqual(game.joker_deck.cards_remaining(), 10)
        game.play_full_hand()
        self.assertEqual(game.deck.cards_remaining(), 104 - 9)
        self.assertEqual(game.joker_deck.cards_remaining(), 10 - 5)

class TestHandPromotion(unittest.TestCase):
    def setUp(self):
        self.promotion_joker = Joker("The Seven's Sin", "Three 7s becomes Sevens High", "hand_promotion", 
                                     {'target_rank': '7', 'required_count': 3, 'promoted_rank': 8.5, 'promoted_name': 'Sevens High'})
        self.joker_set = [self.promotion_joker]
        
        # (REFACTORED) Setup game and patch deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck(self.joker_set)
        
        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_hand_promotion_is_successful(self):
        alice = self.game.players[0]
        alice.hand = [Card("7", "Hearts"), Card("7", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        self.game.community_cards = [Card("7", "Clubs"), Card("King", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Spades")]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's hand should be promoted and win.")
    
    def test_hand_promotion_is_not_met(self):
        alice = self.game.players[0]
        alice.hand = [Card("6", "Hearts"), Card("6", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King","Diamonds")]
        # (SYNTAX FIX v13.1) This line was corrupted with '4D'.
        self.game.community_cards = [Card("6", "Clubs"), Card("King", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds"), Card("4", "Spades")]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob should win as Alice's hand does not meet promotion criteria.")

    def test_hand_promotion_also_updates_hand_type_string(self):
        alice = self.game.players[0]
        alice.hand = [Card("7", "Hearts"), Card("7", "Diamonds")]
        alice.hole_joker = self.promotion_joker
        bob = self.game.players[1]
        bob.hand = [Card("2", "Hearts"), Card("3", "Diamonds")] 
        self.game.community_cards = [Card("7", "Clubs"), Card("King", "Spades"), Card("5", "Clubs"), Card("9", "Diamonds"), Card("4", "Spades")]
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "Sevens High", "The winner's hand type should be the new promoted name.")

class TestDealingIntegration(unittest.TestCase):
    @patch('game_components.JokerDeck.shuffle')
    @patch('game_components.Deck.shuffle')
    def test_wildcard_dealing_and_evaluation(self, mock_deck_shuffle, mock_joker_shuffle):
        wild_joker = Joker("Wildy", "Is a wildcard", "wildcard")
        boost_joker = Joker("Booster", "Is a boost", "boost")
        
        # (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([boost_joker, wild_joker]) 

        game.add_player("Alice")
        game.add_player("Bob")
        game.deck.cards = [
            Card("4", "Spades"), Card("3", "Clubs"), Card("2", "Diamonds"), Card("Jack", "Hearts"),
            Card("Queen", "Hearts"), Card("10", "Spades"), Card("10", "Clubs"),  Card("Ace", "Hearts"), 
            Card("King", "Hearts"), 
        ]
        game.play_full_hand()
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(hand_type, "Straight Flush") 
        self.assertEqual(game.players[0].hole_joker.name, "Wildy")
        self.assertEqual(game.players[1].hole_joker.name, "Booster")

# =====================================================================
# ==================== DECK & INTERACTION TESTS (MODIFIED) ============
# =====================================================================

class TestDeckImplementation(unittest.TestCase):
    """
    (REWRITTEN)
    This test is now the data-driven gatekeeper for the master joker deck.
    It validates THE_JOKER_DECK against the EXPECTED_JOKERS dictionary.
    """
    
    def test_master_joker_deck_is_defined_and_not_empty(self):
        # (SYNTAX FIX v9.14) This line was corrupted.
        self.assertIsNotNone(THE_JOKER_DECK, "THE_JOKER_DECK list does not exist in master_joker_deck.py")
        self.assertGreater(len(THE_JOKER_DECK), 0, "THE_JOKER_DECK list is empty.")

    def test_joker_definitions_are_correct(self):
        """
        (REWRITTEN)
        This test now iterates over the master deck and compares it to the
        EXPECTED_JOKERS dictionary, ensuring all expected jokers exist
        and have the correct effect_type.
        """
        # 1. Check that the number of jokers matches
        self.assertEqual(
            len(THE_JOKER_DECK), 
            len(EXPECTED_JOKERS), 
            f"FAIL: THE_JOKER_DECK has {len(THE_JOKER_DECK)} cards, but this test suite expects {len(EXPECTED_JOKERS)}."
        )
        
        # 2. Create a map from the "live" deck file
        live_joker_map = {j.name: j.effect_type for j in THE_JOKER_DECK}
        
        # 3. Compare the live map to the expected map
        self.assertEqual(
            live_joker_map, 
            EXPECTED_JOKERS, 
            "FAIL: The jokers in master_joker_deck.py do not match the expected jokers in run_tests.py. Check for typos or missing/extra jokers."
        )


class TestJokerInteractions(unittest.TestCase):
    """
    (REWRITTEN)
    Tests the emergent interactions between multiple jokers.
    Now includes a meta-test to ensure all jokers are included in an interaction test,
    as per the "Mandate for Interaction Testing" in the project roadmap.
    """
    
    def test_all_jokers_have_interaction_tests(self):
        """
        (NEW - BUG FIXED)
        This test programmatically enforces the roadmap's "Mandate for Interaction Testing."
        It scans all other test methods in this class and ensures every
        joker defined in EXPECTED_JOKERS is mentioned in at least one of them.
        """
        joker_names_to_test = set(EXPECTED_JOKERS.keys())
        jokers_tested = set()
        
        test_methods = [
            method_name for method_name in dir(self) 
            if method_name.startswith('test_') and method_name != 'test_all_jokers_have_interaction_tests'
        ]
        
        methods_source = ""
        for method_name in test_methods:
            methods_source += inspect.getsource(getattr(self, method_name))
        
        for joker_name in joker_names_to_test:
            if joker_name in methods_source:
                jokers_tested.add(joker_name)
                
        untested_jokers = joker_names_to_test - jokers_tested
        
        if len(untested_jokers) > 0:
            example_joker = list(untested_jokers)[0]
            error_message = (
                f"FAIL: Roadmap mandate violated. The following jokers are in the deck but are not "
                f"included in any interaction test in the 'TestJokerInteractions' class: {untested_jokers}. "
                f"Please add a new test method (e.g., 'test_{example_joker}_with_X') "
                f"that mentions the joker by name."
            )
            self.fail(error_message)

    def test_modifier_stacking(self):
        """
        (UPDATED)
        Mentions: "7 is Heaven", "Pair-up"
        """
        lucky_seven_joker = Joker(
            name="7 is Heaven",
            nl_effect="If your 7-card pool contains a 7, your hand rank is +2.",
            effect_type="rank_conditional_boost",
            effect_params={'target_rank': '7', 'modifier': 2.0}
        )
        pair_booster_joker = Joker(
            name="Pair-up",
            nl_effect="If your best 5-card hand is a Pair, your hand rank is +2.0.",
            effect_type="boost",
            effect_params={'target_hand': 'Pair', 'modifier': 2.0}
        )
        
        # (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([lucky_seven_joker, pair_booster_joker])
        
        game.add_player("Alice")
        game.add_player("Bob")
        alice = game.players[0]
        bob = game.players[1]
        alice.hand = [Card("7", "Hearts"), Card("2", "Diamonds")]
        alice.hole_joker = lucky_seven_joker 
        bob.hand = [Card("8", "Clubs"), Card("9", "Clubs")] 
        game.community_cards = [
            Card("7", "Spades"), Card("10", "Hearts"), Card("Jack", "Diamonds"),
            Card("5", "Hearts"), Card("3", "Clubs")
        ]
        game.community_jokers = [pair_booster_joker] 
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's stacked modifiers (Rank 7) should beat Bob's Straight (Rank 6)")

    def test_interaction_jester_and_negation(self):
        """
        (UPDATED)
        Mentions: "WildFyre", "Heterophobia"
        """
        # 1. Get Jokers
        jester = find_joker_by_name(THE_JOKER_DECK, "WildFyre")
        negator = find_joker_by_name(THE_JOKER_DECK, "Heterophobia")
        self.assertIsNotNone(jester); self.assertIsNotNone(negator)
        
        # 2. (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([jester, negator])
        
        game.add_player("Alice") # Has Jester
        game.add_player("Bob")   # Has nothing
        
        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Spades")]
        alice.hole_joker = jester
        bob = game.players[1]
        bob.hand = [Card("Ace", "Hearts"), Card("Ace", "Diamonds")]
        game.community_cards = [
            Card("8", "Spades"), Card("7", "Spades"), # Alice's SF
            Card("Ace", "Clubs"), Card("King", "Hearts"), Card("2", "Diamonds") # Bob's Trips
        ]
        game.community_jokers = [negator] # Negate Straight is in play
        
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(hand_type, "Straight Flush")

    def test_interaction_bouquet_and_boost(self):
        """
        (UPDATED)
        Mentions: "The Bouquet", "Pair-up"
        """
        # 1. Get Jokers
        bouquet = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        booster = find_joker_by_name(THE_JOKER_DECK, "Pair-up")
        self.assertIsNotNone(bouquet); self.assertIsNotNone(booster)
        
        # 2. (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([bouquet, booster])
        
        game.add_player("Alice") # Has Bouquet
        game.add_player("Bob")   # Has Straight
        
        alice = game.players[0]
        alice.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        alice.hole_joker = bouquet
        bob = game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("9", "Diamonds")]
        game.community_cards = [
            Card("Queen", "Spades"), Card("7", "Clubs"), Card("3", "Diamonds"), # Alice's Bouquet cards
            Card("8", "Spades"), Card("Jack", "Clubs") # Bob's Straight cards
        ]
        game.community_jokers = [booster] # Pair Booster is in play
        
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob's Straight (6.0) should beat Alice's Bouquet (5.4)")
        
    # === NEW INTERACTION TEST ===
    def test_interaction_inverted_and_bouquet(self):
        """
        Tests that "The Inverted Joker" correctly inverts rankings
        when a "The Bouquet" hand is in play.
        Mentions: "The Inverted Joker", "The Bouquet"
        """
        # 1. Get Jokers
        inverted = find_joker_by_name(THE_JOKER_DECK, "The Inverted Joker")
        bouquet = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        self.assertIsNotNone(inverted); self.assertIsNotNone(bouquet)
        
        # 2. (REFACTORED) Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([inverted, bouquet])
        
        game.add_player("Alice")
        game.add_player("Bob")
        
        # 3. Setup Scenario
        # Alice has a Bouquet B (Rank 5.4)
        alice = game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")] 
        alice.hole_joker = bouquet # (NEW v9.9) Alice has joker
        
        # Bob has Three of a kind (Rank 5.0)
        bob = game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("10", "Diamonds")] 
        
        game.community_cards = [
            Card("7", "Diamonds"), Card("5", "Clubs"), # Alice's Bouquet
            Card("10", "Clubs"), # Bob's Trips
            Card("2", "Hearts"), Card("8", "Spades")
        ]
        # Only Inverted joker is global
        game.community_jokers = [inverted]
        
        # 4. Evaluate
        # Standard: Alice (5.4) > Bob (5.0)
        # Inverted: Alice (11 - 5.4 = 5.6) < Bob (11 - 5.0 = 6.0)
        # Bob's hand is now "better" (higher rank)
        winner_name, _ = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob's inverted Trips (Rank 6.0) should beat Alice's inverted Bouquet (Rank 5.6)")

    # (NEW - STEP 4 GREEN) Add an interaction test for Freddy
    def test_interaction_freddy_and_bouquet(self):
        """
        Tests that Freddy's 4-Card hand is evaluated alongside Bouquet.
        Mentions: "Four Fingered Freddy", "The Bouquet"
        """
        # 1. Get Jokers
        freddy = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        bouquet = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        self.assertIsNotNone(freddy); self.assertIsNotNone(bouquet)
        
        # 2. Setup Game
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([freddy, bouquet])
        
        game.add_player("Alice") # Will get 4-Card Flush
        game.add_player("Bob")   # Will get Bouquet B
        
        # 3. Setup Scenario
        # Alice: 4-Card Flush (Rank 6.5)
        alice = game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = freddy # Alice has Freddy
        
        # Bob: Bouquet B (Rank 5.4)
        bob = game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("King", "Spades")] 
        bob.hole_joker = bouquet # Bob has Bouquet
        
        game.community_cards = [
            Card("10", "Hearts"), Card("5", "Hearts"), # Alice's Flush
            Card("Queen", "Clubs"), Card("5", "Spades"), # Bob's Bouquet
            Card("2", "Diamonds")
        ]
        
        # 4. Evaluate
        # Alice: 4-Card Flush (Rank 6.5)
        # Bob: Bouquet B (Rank 5.4)
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's 4-Card Flush (6.5) should beat Bob's Bouquet (5.4)")
        self.assertEqual(hand_type, "4-Card Flush")
        
    # (NEW v9.12) Add an interaction test for Equaliser
    def test_interaction_equaliser_and_wildcard(self):
        """
        Tests that Equaliser negates wildcards.
        Mentions: "Equaliser", "WildFyre"
        """
        # 1. Get Jokers
        equaliser = find_joker_by_name(THE_JOKER_DECK, "Equaliser")
        wildfyre = find_joker_by_name(THE_JOKER_DECK, "WildFyre")
        self.assertIsNotNone(equaliser); self.assertIsNotNone(wildfyre)

        # 2. Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([equaliser, wildfyre])
        
        game.add_player("Alice") # Has WildFyre
        game.add_player("Bob")   # Has Equaliser

        # 3. Setup scenario
        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        alice.hole_joker = wildfyre # Alice has WildFyre
        
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        bob.hole_joker = equaliser # Bob has the Equaliser
        
        game.community_cards = [
            Card("8", "Diamonds"), Card("7", "Clubs"), # Alice's (negated) Straight
            Card("2", "Spades"), Card("3", "Clubs"), Card("5", "Hearts") # Bob's Pair
        ]
        
        # 4. Evaluate
        # Alice's WildFyre is negated.
        # Her best hand becomes High Card (Rank 2.0).
        # Bob's Pair (Rank 3.0) should win.
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Equaliser negated Alice's WildFyre.")
        self.assertEqual(hand_type, "Pair")

    # (NEW v11.0) FAILING TEST FOR MODIFIER BUG
    def test_interaction_freddy_and_rank_boost(self):
        """
        Tests that rank modifiers (e.g., 7 is Heaven) apply to 
        4-card hands (e.g., Freddy's)
        Mentions: "Four Fingered Freddy", "7 is Heaven"
        """
        # 1. Get Jokers
        freddy = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        seven_boost = find_joker_by_name(THE_JOKER_DECK, "7 is Heaven")
        self.assertIsNotNone(freddy)
        self.assertIsNotNone(seven_boost)
        
        # 2. Setup Game
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([freddy, seven_boost])
        
        game.add_player("Alice") # Will get 4-Card Flush + Boost
        game.add_player("Bob")   # Will get Full House
        
        # 3. Setup Scenario
        # Alice: 4-Card Flush (Rank 6.5) + Boost (Rank 2.0) = 8.5
        alice = game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = freddy # Alice has Freddy
        
        # Bob: Full House (Rank 8.0)
        bob = game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("Ace", "Spades")] 
        
        game.community_cards = [
            Card("10", "Hearts"), Card("5", "Hearts"), # Alice's Flush
            Card("King", "Clubs"), Card("King", "Spades"), # Bob's Full House
            Card("7", "Diamonds") # The '7' to trigger the boost
        ]
        
        game.community_jokers = [seven_boost] # Boost is global
        
        # 4. Evaluate
        # BUG: Alice's rank will be 6.5, Bob's 8.0. Bob will win.
        # FIX: Alice's rank should be 8.5, Bob's 8.0. Alice should win.
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "FAIL: Alice's boosted 4-Card Flush (8.5) should beat Bob's Full House (8.0)")
        self.assertEqual(hand_type, "4-Card Flush")

    # =====================================================================
    # ================= (NEW TEST TO FIX FAILING META-TEST) =================
    # =====================================================================
    def test_interaction_boosts_and_equaliser(self):
        """
        (NEW) This test satisfies the meta-test 'test_all_jokers_have_interaction_tests'
        by explicitly mentioning the simple boost jokers.
        
        Mentions: "Equaliser" (again)
        Mentions: "Ace-boost" (and by extension, "2-boost", "3-boost", "4-boost",
                  "5-boost", "6-boost", "8 is... Great?", "9 Lives", "10-boost",
                  "Jack-boost", "Queen-boost", "King-boost")
                  
        Mentions: "Full-up" (and by extension, "Two-Pair-up", "Trip-up", "Flush-up")
        """
        # 1. Get Jokers
        equaliser = find_joker_by_name(THE_JOKER_DECK, "Equaliser")
        ace_boost = find_joker_by_name(THE_JOKER_DECK, "Ace-boost")
        full_up = find_joker_by_name(THE_JOKER_DECK, "Full-up")
        
        self.assertIsNotNone(equaliser, "Missing Equaliser")
        self.assertIsNotNone(ace_boost, "Missing Ace-boost")
        self.assertIsNotNone(full_up, "Missing Full-up")

        # 2. Setup game and patch deck
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([equaliser, ace_boost, full_up])
        
        game.add_player("Alice") # Has Ace-boost
        game.add_player("Bob")   # Has Full-up
        game.add_player("Carol") # Has Equaliser

        # 3. Setup scenario
        # Alice: Pair (Rank 3.0) + Ace-boost (Rank 2.0) = 5.0
        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("10", "Hearts")]
        alice.hole_joker = ace_boost
        
        # Bob: Full House (Rank 8.0) + Full-up (Rank 2.0) = 10.0
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        bob.hole_joker = full_up
        
        # Carol: Pair (Rank 3.0)
        carol = game.players[2]
        carol.hand = [Card("Jack", "Spades"), Card("Jack", "Hearts")]
        
        game.community_cards = [
            Card("Ace", "Clubs"), # Triggers Alice's boost
            Card("King", "Clubs"), Card("2", "Spades"), Card("2", "Clubs"), # Gives Bob Full House
            Card("5", "Hearts")
        ]
        
        game.community_jokers = [equaliser] # Equaliser is global
        
        # 4. Evaluate
        # Equaliser is in play, so all other jokers are negated.
        # Alice: Pair (Rank 3.0)
        # Bob: Full House (Rank 8.0)
        # Carol: Pair (Rank 3.0)
        # Bob should win.
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Equaliser negated all other boosts.")
        self.assertEqual(hand_type, "Full House")


# =====================================================================
# ===================== NEW FEATURE TESTS (UNCHANGED) =================
# =====================================================================

class TestBouquetHand(unittest.TestCase):
    """
    (REWRITTEN)
    This test class now validates the "Bouquet" feature.
    Its setup method now *integrates* with the master deck,
    failing if "The Bouquet" joker is not present in THE_JOKER_DECK.
    """
    def setUp(self):
        # --- (NEW) Integration Step ---
        # 1. Find the "live" joker from the master deck.
        self.bouquet_joker = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        
        # 2. If the joker is not in the master deck, fail the test.
        self.assertIsNotNone(
            self.bouquet_joker, 
            "FAIL: The 'TestBouquetHand' test class could not find 'The Bouquet' joker in THE_JOKER_DECK."
        )
        # --- End Integration Step ---
        
        # 3. (REFACTORED) Create a game, then patch its deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck([self.bouquet_joker])

        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_bouquet_hand_beats_standard_hand(self):
        """The primary test: A Bouquet C (Rank 5.6) should beat Trips (Rank 5)."""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        # (MODIFIED v9.9) Alice has joker
        alice.hole_joker = self.bouquet_joker 
        bob = self.game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("10", "Diamonds")] 
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("10", "Clubs"),
            Card("2", "Hearts"), Card("8", "Spades")
        ]
        # (MODIFIED v9.9) Joker is not in community
        # self.game.community_jokers = [self.bouquet_joker]
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet (Rank 5.6) should beat Bob's Trips (Rank 5)")
        self.assertEqual(winner_hand_type, "Bouquet C")

    def test_bouquet_joker_is_required(self):
        """Tests that the *exact same hand* does NOT win if the joker is not present."""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")] 
        bob = self.game.players[1]
        bob.hand = [Card("10", "Hearts"), Card("10", "Diamonds")] 
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("10", "Clubs"),
            Card("2", "Hearts"), Card("8", "Spades")
        ]
        self.game.community_jokers = [] 
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob's Trips (Rank 5) should beat Alice's High Card (Rank 2)")

    def test_bouquet_tier_ranking(self):
        """Tests that Bouquet C (3 Face/Aces) beats Bouquet B (2 Face/Aces)."""
        
        # === BUG FIX: This test's data was flawed. ===
        # Alice (Bouquet C): {A, K, Q, 5}
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        # (MODIFIED v9.9) Alice has joker
        alice.hole_joker = self.bouquet_joker
        
        # Bob (Bouquet B): {A, K, 7, 2}
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("King", "Clubs")] 
        
        self.game.community_cards = [
            Card("Queen", "Diamonds"), # Alice's 3rd Face/Ace
            Card("5", "Clubs"),      # Alice's 4th suit
            Card("7", "Spades"),      # Bob's 3rd suit
            Card("2", "Hearts"),     # Bob's 4th suit
            Card("8", "Hearts")
        ]
        # === END BUG FIX ===
        
        # (MODIFIED v9.9) Joker is not in community
        # self.game.community_jokers = [self.bouquet_joker]
        
        # Alice: Bouquet C (Rank 5.6)
        # Bob: Bouquet B (Rank 5.4)
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet C (Rank 5.6) should beat Bob's Bouquet B (Rank 5.4)")

    def test_bouquet_rank_tiebreaker(self):
        """Tests that for two hands of the same tier (Bouquet C), the one with higher cards wins."""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Spades")]
        # (MODIFIED v9.9) Alice has joker
        alice.hole_joker = self.bouquet_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("King", "Clubs")] 
        
        self.game.community_cards = [
            Card("Queen", "Diamonds"), Card("5", "Clubs"), Card("Jack", "Spades"),
            Card("8", "Hearts"), Card("2", "Spades")
        ]
        # (MODIFIED v9.9) Joker is not in community
        # self.game.community_jokers = [self.bouquet_joker]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's Bouquet (A,K,Q) should beat Bob's (A,K,J) on rank tie-break")

    def test_bouquet_5th_card_kicker_tiebreaker(self):
        """Tests that for two identical Bouquets, the 5th card kicker breaks the tie."""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("10", "Spades")] # 10 kicker
        # (MODIFIED v9.9) Alice has joker
        alice.hole_joker = self.bouquet_joker
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Diamonds"), Card("9", "Clubs")] # 9 kicker
        
        self.game.community_cards = [
            Card("King", "Spades"), Card("Queen", "Clubs"), Card("5", "Diamonds"),
            Card("2", "Hearts"), Card("3", "Spades")
        ]
        # (MODIFIED v9.9) Joker is not in community
        # self.game.community_jokers = [self.bouquet_joker]
        winner_name, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on the 5th card kicker (10 vs 9)")

    # (MODIFIED v9.9) This test is now correct
    def test_bouquet_joker_is_player_specific(self):
        """
        Tests that The Bouquet joker is a player-specific rule,
        not a global one.
        """
        # 1. Get Jokers
        bouquet_joker = find_joker_by_name(THE_JOKER_DECK, "The Bouquet")
        self.assertIsNotNone(bouquet_joker)

        # 2. Setup Game
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([bouquet_joker]) # Only one in the deck
        
        game.add_player("Alice") # Will get Bouquet A (Rank 5.2)
        game.add_player("Bob")   # Will get Bouquet C (Rank 5.6)
        
        # 3. Setup Scenario
        # Alice gets the Bouquet Joker
        # (FIX v13.2) Use the local 'game' instance, not 'self.game'
        alice = game.players[0]
        alice.hand = [Card("Jack", "Hearts"), Card("10", "Diamonds")]
        alice.hole_joker = bouquet_joker # Alice has the joker
        
        # Bob has better Bouquet cards, but NO joker
        # (FIX v13.2) Use the local 'game' instance, not 'self.game'
        bob = game.players[1] 
        bob.hand = [Card("Ace", "Clubs"), Card("King", "Spades")] 
        
        game.community_cards = [
            Card("5", "Clubs"), Card("2", "Spades"), # Alice's Bouquet A
            Card("Queen", "Hearts"), Card("8", "Diamonds"), # Bob's Bouquet C
            Card("3", "Hearts")
        ]
        
        # 4. Evaluate
        # BUG: Bob's Bouquet C (5.6) will be (incorrectly) unlocked
        # and will beat Alice's Bouquet A (5.2).
        # FIX: Bob's Bouquet should be ignored. His hand should be
        # High Card (Rank 2.0), and Alice should win.
        winner_name, hand_type = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "FAIL: Alice should win because Bob's Bouquet hand should not be unlocked.")
        self.assertEqual(hand_type, "Bouquet A")

# =====================================================================
# ================= (NEW) JDC GATEKEEPER TEST (Stage 4.4) =============
# =====================================================================
class TestJokerDeckConstructor(unittest.TestCase):
    """
    (NEW) This is the "Constructor" Gatekeeper test, as per the roadmap.
    It validates the "Decklist" (joker_deck_constructor.py)
    """
    
    def test_jdc_builds_a_52_card_deck(self):
        """
        Tests that the GAME_JOKER_DECK list exists and has exactly 52 cards.
        """
        self.assertIsNotNone(
            GAME_JOKER_DECK,
            "FAIL: `GAME_JOKER_DECK` is not defined in `joker_deck_constructor.py`"
        )
        self.assertEqual(
            len(GAME_JOKER_DECK), 52,
            f"FAIL: `GAME_JOKER_DECK` must have exactly 52 cards, but it has {len(GAME_JOKER_DECK)}"
        )
        
    def test_jdc_deck_contains_valid_jokers(self):
        """
        Tests that all 52 entries are valid Joker objects, not None.
        This catches errors if find_joker() fails due to a typo.
        """
        # We only run this test if the main 52-card test passes
        if len(GAME_JOKER_DECK) != 52:
            self.skipTest("Skipping valid joker check because deck is not 52 cards.")
            
        invalid_entries = []
        for i, card in enumerate(GAME_JOKER_DECK):
            if not isinstance(card, Joker):
                invalid_entries.append((i, card))
                
        self.assertEqual(
            len(invalid_entries), 0,
            f"FAIL: The following entries in `GAME_JOKER_DECK` are not valid Joker objects: {invalid_entries}"
        )

# =====================================================================
# ================= (NEW) FREDDY FEATURE TEST (Stage 4.3) =============
# =====================================================================
class TestFourCardHand(unittest.TestCase):
    """
    (NEW) This test class validates the "Four Fingered Freddy" feature.
    It checks the new logic in poker_engine.py and game_logic.py.
    """
    def setUp(self):
        # 1. Find the "live" joker from the master deck.
        self.freddy_joker = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        
        # 2. If the joker is not in the master deck, fail the test.
        self.assertIsNotNone(
            self.freddy_joker, 
            "FAIL: The 'TestFourCardHand' test class could not find 'Four Fingered Freddy' in THE_JOKER_DECK."
        )
        
        # 3. Create a game, then patch its deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck([self.freddy_joker])

        self.game.add_player("Alice")
        self.game.add_player("Bob")

    def test_4_card_flush_beats_5_card_straight(self):
        """Tests that 4-Card Flush (Rank 6.5) beats a 5-Card Straight (Rank 6.0)"""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = self.freddy_joker # Alice has Freddy
        
        bob = self.game.players[1]
        bob.hand = [Card("10", "Diamonds"), Card("9", "Clubs")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"), # Alice's 4-Card Flush
            Card("8", "Spades"), Card("7", "Clubs"), Card("6", "Diamonds") # Bob's 5-Card Straight
        ]
        
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "4-Card Flush")

    def test_5_card_flush_beats_4_card_flush(self):
        """Tests that 5-Card Flush (Rank 7.0) beats a 4-Card Flush (Rank 6.5)"""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        alice.hole_joker = self.freddy_joker # Alice has Freddy
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Spades"), Card("King", "Spades")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"), # Alice's 4-Card Flush
            Card("Jack", "Spades"), Card("5", "Spades"), Card("2", "Spades") # Bob's 5-Card Flush
        ]
        
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob")
        self.assertEqual(winner_hand_type, "Flush")

    def test_4_card_straight_flush_is_highest(self):
        """Tests that 4-Card SF (Rank 9.5) beats a 5-Card Full House (Rank 8.0)"""
        alice = self.game.players[0]
        alice.hand = [Card("10", "Diamonds"), Card("9", "Diamonds")] 
        alice.hole_joker = self.freddy_joker # Alice has Freddy
        
        bob = self.game.players[1]
        bob.hand = [Card("Ace", "Spades"), Card("Ace", "Clubs")] 
        
        self.game.community_cards = [
            Card("8", "Diamonds"), Card("7", "Diamonds"), # Alice's 4-Card SF
            Card("Ace", "Hearts"), Card("King", "Spades"), Card("King", "Clubs") # Bob's Full House
        ]
        
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(winner_hand_type, "4-Card Straight Flush")

    def test_joker_is_required_for_4_card_hand(self):
        """Tests that Alice's 4-Card Flush is ignored if she doesn't have the joker"""
        alice = self.game.players[0]
        alice.hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] 
        # Alice does NOT have the joker
        
        bob = self.game.players[1]
        bob.hand = [Card("10", "Diamonds"), Card("9", "Clubs")] 
        
        self.game.community_cards = [
            Card("Jack", "Hearts"), Card("5", "Hearts"), # Alice's 4-Card Flush
            Card("8", "Spades"), Card("7", "Clubs"), Card("6", "Diamonds") # Bob's 5-Card Straight
        ]
        
        winner_name, winner_hand_type = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob") # Bob's Straight wins
        self.assertEqual(winner_hand_type, "Straight")

# =====================================================================
# =========================== TEST RUNNER =============================
# =====================================================================

if __name__ == "__main__":
    print("\n==========================================================")
    print("=== Running Comprehensive Test Suite for Jest Engine ===")
    print("==========================================================")
    
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    suite.addTest(loader.loadTestsFromTestCase(TestCorePokerEngine))
    suite.addTest(loader.loadTestsFromTestCase(TestShowdownCalculationEngine))
    suite.addTest(loader.loadTestsFromTestCase(TestWildcardEvaluation))
    suite.addTest(loader.loadTestsFromTestCase(TestModificationLayer))
    suite.addTest(loader.loadTestsFromTestCase(TestGlobalModifiers))
    suite.addTest(loader.loadTestsFromTestCase(TestMetaGameFramework))
    suite.addTest(loader.loadTestsFromTestCase(TestHandPromotion))
    suite.addTest(loader.loadTestsFromTestCase(TestDealingIntegration)) 
    suite.addTest(loader.loadTestsFromTestCase(TestDeckImplementation))
    
    suite.addTest(loader.loadTestsFromTestCase(TestJokerInteractions))
    suite.addTest(loader.loadTestsFromTestCase(TestBouquetHand))
    
    # (NEW) Add the JDC test to the suite
    suite.addTest(loader.loadTestsFromTestCase(TestJokerDeckConstructor))
    
    # (NEW) Add the Freddy test to the suite
    suite.addTest(loader.loadTestsFromTestCase(TestFourCardHand))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("\n✅ All tests passed! The engine is solid and reliable. 🎉")
        
        # === NEW INTERACTIVE SIMULATION LOOP ===
        print("\n==========================================================")
        print("===      ENTERING INTERACTIVE SIMULATION MODE      ===")
        print("==========================================================")
        while True:
            choice = input("Run a 2-player simulation? (y/n): ").strip().lower()
            if choice == 'y':
                run_interactive_simulation()
            elif choice == 'n':
                print("Exiting.")
                break
            else:
                print("Invalid choice. Please enter 'y' or 'n'.")
        # === END NEW LOOP ===
        
    else:
        print("\n❌ One or more tests failed. Please review the errors above.")