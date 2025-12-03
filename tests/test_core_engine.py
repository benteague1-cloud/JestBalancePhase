import unittest
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.poker_engine import has_flush, has_straight, find_best_hand
from src.core.game_logic import TexasHoldemGame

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
        game = TexasHoldemGame(num_decks=2)
        game.add_player("Alice")
        game.add_player("Bob")
        
        game.players[0].hand = [Card("Ace", "Spades"), Card("King", "Spades")] # Alice (Winner)
        game.players[1].hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] # Bob
        game.community_cards = [Card("Queen", "Spades"), Card("10", "Spades"), Card("5", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on suit (Spades > Hearts)")
    
    def test_multi_deck_suit_tiebreaker_inverted(self):
        """Tests the suit tie-breaker in the opposite direction to ensure order doesn't matter"""
        game = TexasHoldemGame(num_decks=2)
        game.add_player("Bob")
        game.add_player("Alice")

        game.players[0].hand = [Card("Ace", "Hearts"), Card("King", "Hearts")] # Bob
        game.players[1].hand = [Card("Ace", "Spades"), Card("King", "Spades")] # Alice (Winner)
        game.community_cards = [Card("Queen", "Spades"), Card("10", "Spades"), Card("5", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win on suit, regardless of player order")

    def test_identical_hand_player_order_tiebreaker(self):
        """
        Tests Bug #2: For two PERFECTLY identical hands (rank and suit),
        the player with the lower index (added first) should win.
        """
        game = TexasHoldemGame(num_decks=2)
        game.add_player("Alice") # Player 0
        game.add_player("Bob")   # Player 1
        
        game.players[0].hand = [Card("King", "Spades"), Card("Queen", "Spades")]
        game.players[1].hand = [Card("King", "Spades"), Card("Queen", "Spades")] # From Deck 2
        game.community_cards = [Card("10", "Spades"), Card("8", "Spades"), Card("7", "Spades"), Card("2", "Clubs"), Card("3", "Diamonds")]
        
        winner_name, _, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice (Player 0) should win the final tie-breaker for identical hands")

    def test_identical_hand_player_order_tiebreaker_INVERTED(self):
        """
        Tests Bug #2 (Inverted): For two identical hands in lowball,
        the player with the HIGHER index (added last) should win.
        """
        upside_down_joker = Joker("The Upside Down", "Lowest hand wins.", "global_rule_change", {'rule': 'lowball'})
        
        lowball_game = TexasHoldemGame(num_decks=2)
        lowball_game.joker_deck = JokerDeck([upside_down_joker])
        
        lowball_game.add_player("Alice") # Player 0
        lowball_game.add_player("Bob")   # Player 1

        alice = lowball_game.players[0]
        alice.hand = [Card("7", "Diamonds"), Card("5", "Diamonds")]
        bob = lowball_game.players[1]
        bob.hand = [Card("7", "Diamonds"), Card("5", "Diamonds")] # From Deck 2
        
        lowball_game.community_cards = [
            Card("4", "Diamonds"), Card("3", "Diamonds"), Card("2", "Diamonds"),
            Card("8", "Hearts"), Card("9", "Clubs")
        ]
        lowball_game.community_jokers = [upside_down_joker]
        
        winner_name, _, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Bob", "Bob (Player 1) should win the *inverted* final tie-breaker")

if __name__ == "__main__":
    unittest.main()
