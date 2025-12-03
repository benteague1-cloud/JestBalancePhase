import unittest
from unittest.mock import patch, ANY
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.game_logic import TexasHoldemGame
from src.core.joker_effects import JOKER_EFFECTS

class TestShowdownCalculationEngine(unittest.TestCase):
    """(Restored) Validates the framework of the Showdown Calculation Engine."""
    def setUp(self):
        self.joker_set = [Joker("Wild", "", "wildcard"), Joker("Boost", "", "boost")]
        # (REFACTORED) We create a game, then patch its deck
        self.game = TexasHoldemGame()
        self.game.joker_deck = JokerDeck(self.joker_set)
        
        self.game.add_player("Alice")
        self.game.add_player("Bob")

    @patch('src.core.game_logic.TexasHoldemGame._find_best_hand_with_wildcards')
    @patch('src.core.game_logic.find_best_hand')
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
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Bob")

    def test_conditional_joker_activation(self):
        alice = self.game.players[0]
        alice.hand = [Card("10", "Spades"), Card("10", "Clubs")] 
        alice.hole_joker = self.lucky_seven_joker
        bob = self.game.players[1]
        bob.hand = [Card("Jack", "Hearts"), Card("Jack", "Clubs")] 
        self.game.community_cards = [Card("2", "Spades"), Card("3", "Clubs"), Card("7", "Diamonds"), Card("9", "Hearts"), Card("King", "Spades")]
        winner_name, _, _ = self.game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win when condition is met")
        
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
        winner_name2, _, _ = game2.determine_winner()
        self.assertEqual(winner_name2, "Bob", "Bob should win when condition is not met")

    def test_rank_conditional_boost(self):
        lucky_seven_joker = Joker("Lucky Seven", "+2 if 7 is in 7-card pool", "rank_conditional_boost", 
                                  {'target_rank': '7', 'modifier': 2.0})
        
        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([lucky_seven_joker])
        
        game.add_player("Alice")
        game.add_player("Bob")
        alice = game.players[0]
        alice.hand = [Card("2", "Spades"), Card("2", "Clubs")] 
        alice.hole_joker = lucky_seven_joker
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Clubs")] 
        game.community_cards = [Card("3", "Diamonds"), Card("Ace", "Clubs"), Card("Queen", "Spades"), Card("9", "Hearts"), Card("7", "Clubs")]
        winner_name, _, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win, her 7-card pool has a 7")

    def test_hand_specific_boosters(self):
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
        winner_name, _, _ = game2.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice's boosted Pair (Rank 7) should beat Bob's Straight (Rank 6)")

if __name__ == "__main__":
    unittest.main()
