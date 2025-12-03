import unittest
import time
from src.core.game_logic import TexasHoldemGame
from src.core.definitions import Card
from src.core.master_joker_deck import THE_JOKER_DECK

class TestWildfyreScaling(unittest.TestCase):
    def setUp(self):
        self.wildfyre_template = next(j for j in THE_JOKER_DECK if j.name == "WildFyre")

    def test_three_wildcards(self):
        """Verify that 3 wildcards are correctly processed to form a Royal Flush."""
        print("\nTesting 3 Wildcards...")
        
        # Create 3 Wildfyre jokers
        jokers = [self.wildfyre_template] * 3
        
        game = TexasHoldemGame(joker_deck_list=jokers)
        game.add_player("TestPlayer")
        player = game.players[0]
        
        # Player has 10 of Spades and 1 Wildfyre
        player.hand = [Card("10", "Spades"), Card("2", "Hearts")] 
        player.hole_joker = self.wildfyre_template
        
        # Community has 2 Wildfyres and some filler cards
        game.community_cards = [Card("3", "Diamonds"), Card("4", "Clubs"), Card("5", "Hearts")]
        game.community_jokers = [self.wildfyre_template, self.wildfyre_template]
        
        # Total: 10S + 3 Wildcards. 
        # Should form Royal Flush (10S, JS, QS, KS, AS) using the 3 wildcards as J, Q, K, A (one missing? No, 10, J, Q, K, A is 5 cards. 10 + 3 wild = 4 cards. Need 1 more.)
        # Wait. 10S + 3 Wildcards = 4 cards.
        # We need 5 cards for a Royal Flush.
        # The best hand logic will pick 5 cards from (Player Hand + Community Cards + Wildcard Substitutions).
        # Player Hand: 10S, 2H
        # Community: 3D, 4C, 5H
        # Wildcards: 3
        # Total pool size: 5 real cards + 3 wildcards = 8? No.
        # The wildcard logic substitutes wildcards with real cards from the deck.
        # So we iterate combinations of 3 cards from the deck.
        # One combination will be (Jack Spades, Queen Spades, King Spades).
        # Then we have: 10S, 2H, 3D, 4C, 5H + JS, QS, KS.
        # Best hand: 10S, JS, QS, KS... and we need Ace Spades.
        # We don't have Ace Spades.
        # So 10S + 3 Wildcards is NOT a Royal Flush unless Ace Spades is on the board.
        
        # Let's adjust: Give 10S and AS.
        player.hand = [Card("10", "Spades"), Card("Ace", "Spades")]
        # Now we have 10S, AS. We need J, Q, K.
        # 3 Wildcards can provide J, Q, K.
        
        start = time.time()
        results = game.evaluate_all_players()
        end = time.time()
        
        print(f"3 Wildcards evaluation took {end - start:.4f} seconds")
        
        # results[0] is [name, hand_type, rank, ...]
        # Note: The engine currently returns "Straight Flush" for Royal Flush.
        self.assertEqual(results[0][1], "Straight Flush", f"Expected Straight Flush, got {results[0][1]}")

    def test_four_wildcards_performance(self):
        """Verify that 4 wildcards run without crashing and check performance."""
        print("\nTesting 4 Wildcards...")
        
        jokers = [self.wildfyre_template] * 4
        
        game = TexasHoldemGame(joker_deck_list=jokers)
        game.add_player("TestPlayer")
        player = game.players[0]
        
        # Player has 10S
        player.hand = [Card("10", "Spades"), Card("2", "Hearts")]
        player.hole_joker = self.wildfyre_template
        
        # Community has 3 Wildfyres
        game.community_cards = [Card("3", "Diamonds"), Card("4", "Clubs"), Card("5", "Hearts")]
        game.community_jokers = [self.wildfyre_template] * 3
        
        # Total 4 wildcards.
        # 10S + 4 Wildcards.
        # Can form Royal Flush easily (10S + J, Q, K, A).
        
        start = time.time()
        results = game.evaluate_all_players()
        end = time.time()
        
        print(f"4 Wildcards evaluation took {end - start:.4f} seconds")
        
        self.assertEqual(results[0][1], "Straight Flush", f"Expected Straight Flush, got {results[0][1]}")

if __name__ == '__main__':
    unittest.main()
