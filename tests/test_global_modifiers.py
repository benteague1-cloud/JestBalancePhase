import unittest
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.game_logic import TexasHoldemGame
from src.core.master_joker_deck import THE_JOKER_DECK

def find_joker_by_name(deck, name):
    """Finds the first joker with a matching name from the deck."""
    for joker in deck:
        if joker.name == name:
            return joker
    return None

class TestGlobalModifiers(unittest.TestCase):
    
    def test_lowball_ranking_inversion(self):
        """
        (REFACTORED) Tests the lowball logic using the *real* joker
        from the master deck.
        """
        inverted_joker = find_joker_by_name(THE_JOKER_DECK, "The Inverted Joker")
        self.assertIsNotNone(inverted_joker, "Could not find 'The Inverted Joker' in master_joker_deck.py")
        
        lowball_game = TexasHoldemGame()
        lowball_game.joker_deck = JokerDeck([inverted_joker])
        
        lowball_game.add_player("Alice")
        lowball_game.add_player("Bob")
        
        alice = lowball_game.players[0]
        alice.hand = [Card("9", "Hearts"), Card("2", "Diamonds")] # Weak 9-high
        bob = lowball_game.players[1]
        bob.hand = [Card("Ace", "Hearts"), Card("Ace", "Diamonds")] # Strong Trips
        lowball_game.community_cards = [Card("Ace", "Clubs"), Card("5", "Spades"), Card("King", "Hearts")]
        lowball_game.community_jokers = [inverted_joker]

        winner_name, _, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Alice")

    def test_hand_negation_global_rule(self):
        """
        (REFACTORED) Tests the negation logic using the *real* joker
        from the master deck. (Now uses 'Heterophobia')
        """
        negation_joker = find_joker_by_name(THE_JOKER_DECK, "Heterophobia")
        self.assertIsNotNone(negation_joker, "Could not find 'Heterophobia' in master_joker_deck.py")

        negation_game = TexasHoldemGame()
        negation_game.joker_deck = JokerDeck([negation_joker])
        
        negation_game.add_player("Alice")
        negation_game.add_player("Bob")
        
        alice = negation_game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        bob = negation_game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        negation_game.community_cards = [Card("8", "Diamonds"), Card("7", "Clubs"), Card("6", "Spades"), Card("6", "Clubs"), Card("King", "Spades")]
        negation_game.community_jokers = [negation_joker]
        
        winner_name, hand_type, _ = negation_game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Alice's Straight was negated.")
        self.assertEqual(hand_type, "Full House") 
        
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
        winner_name2, _, _ = game2.determine_winner()
        self.assertEqual(winner_name2, "Bob", "FAIL: Bob should win; global rule applies from Alice's hand.")

    def test_lowball_suit_tiebreaker(self):
        """
        (REFACTORED) Tests the lowball suit logic using the *real* joker.
        """
        inverted_joker = find_joker_by_name(THE_JOKER_DECK, "The Inverted Joker")
        self.assertIsNotNone(inverted_joker, "Could not find 'The Inverted Joker' in master_joker_deck..py")
        
        lowball_game = TexasHoldemGame(num_decks=2)
        lowball_game.joker_deck = JokerDeck([inverted_joker])

        lowball_game.add_player("Alice")
        lowball_game.add_player("Bob")

        alice = lowball_game.players[0]
        alice.hand = [Card("7", "Diamonds"), Card("5", "Clubs")] # Diamond = best lowball suit
        bob = lowball_game.players[1]
        bob.hand = [Card("7", "Spades"), Card("5", "Hearts")] # Spade = worst lowball suit
        
        lowball_game.community_cards = [
            Card("4", "Diamonds"), Card("3", "Clubs"), Card("2", "Spades"), 
            Card("8", "Hearts"), Card("9", "Clubs")
        ]
        lowball_game.community_jokers = [inverted_joker]
        
        winner_name, _, _ = lowball_game.determine_winner()
        self.assertEqual(winner_name, "Alice", "Alice should win: her Diamond (1) is the 'best' suit in lowball, beating Bob's Spade (4)")

    def test_heterophobia_negates_4_card_straight(self):
        """Tests that Heterophobia also negates Freddy's 4-card hands."""
        negator = find_joker_by_name(THE_JOKER_DECK, "Heterophobia")
        freddy = find_joker_by_name(THE_JOKER_DECK, "Four Fingered Freddy")
        self.assertIsNotNone(negator); self.assertIsNotNone(freddy)

        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([negator, freddy])
        
        game.add_player("Alice")
        game.add_player("Bob")

        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("9", "Hearts")]
        alice.hole_joker = freddy
        
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        
        game.community_cards = [
            Card("8", "Diamonds"), Card("7", "Clubs"),
            Card("2", "Spades"), Card("3", "Clubs"), Card("5", "Hearts")
        ]
        game.community_jokers = [negator]
        
        winner_name, hand_type, _ = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob's Pair should win because Alice's 4-Card Straight was negated.")
        self.assertEqual(hand_type, "Pair")
        
    def test_equaliser_negates_all_other_jokers(self):
        """Tests that Equaliser negates all other joker effects."""
        equaliser = find_joker_by_name(THE_JOKER_DECK, "Equaliser")
        seven_boost = find_joker_by_name(THE_JOKER_DECK, "7 is Heaven")
        self.assertIsNotNone(equaliser); self.assertIsNotNone(seven_boost)

        game = TexasHoldemGame()
        game.joker_deck = JokerDeck([equaliser, seven_boost])
        
        game.add_player("Alice")
        game.add_player("Bob")

        alice = game.players[0]
        alice.hand = [Card("10", "Spades"), Card("10", "Hearts")]
        alice.hole_joker = seven_boost
        
        bob = game.players[1]
        bob.hand = [Card("King", "Hearts"), Card("King", "Diamonds")]
        bob.hole_joker = equaliser
        
        game.community_cards = [
            Card("7", "Clubs"),
            Card("2", "Spades"), Card("3", "Clubs"), Card("5", "Hearts")
        ]
        
        winner_name, hand_type, _ = game.determine_winner()
        self.assertEqual(winner_name, "Bob", "FAIL: Bob should win because Equaliser negated Alice's boost.")
        self.assertEqual(hand_type, "Pair")

if __name__ == "__main__":
    unittest.main()
