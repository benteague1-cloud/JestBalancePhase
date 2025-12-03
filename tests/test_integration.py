import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from unittest.mock import patch
from src.core.definitions import Card, Joker
from src.core.game_components import JokerDeck
from src.core.game_logic import TexasHoldemGame
try:
    from src.config.joker_deck_constructor import GAME_JOKER_DECK
except ImportError:
    GAME_JOKER_DECK = []

class TestMetaGameFramework(unittest.TestCase):
    def test_deck_is_persistent_across_full_hands(self):
        joker_pool = [Joker("Test", "", "boost")] * 20
        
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
        
        game = TexasHoldemGame(num_decks=2)
        game.joker_deck = JokerDeck(joker_pool)

        game.add_player("P1"); game.add_player("P2")
        self.assertEqual(game.deck.cards_remaining(), 104)
        self.assertEqual(game.joker_deck.cards_remaining(), 10)
        game.play_full_hand()
        self.assertEqual(game.deck.cards_remaining(), 104 - 9)
        self.assertEqual(game.joker_deck.cards_remaining(), 10 - 5)

class TestDealingIntegration(unittest.TestCase):
    @patch('src.core.game_components.JokerDeck.shuffle')
    @patch('src.core.game_components.Deck.shuffle')
    def test_wildcard_dealing_and_evaluation(self, mock_deck_shuffle, mock_joker_shuffle):
        wild_joker = Joker("Wildy", "Is a wildcard", "wildcard")
        boost_joker = Joker("Booster", "Is a boost", "boost")
        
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
        winner_name, hand_type, _ = game.determine_winner()
        self.assertEqual(winner_name, "Alice")
        self.assertEqual(hand_type, "Straight Flush") 
        self.assertEqual(game.players[0].hole_joker.name, "Wildy")
        self.assertEqual(game.players[1].hole_joker.name, "Booster")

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

    winner_name, winner_hand, _ = game.determine_winner()
    
    print("\n==========================================================")
    print(f"WINNER: {winner_name} with a {winner_hand}")
    print("==========================================================\n")

if __name__ == "__main__":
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
