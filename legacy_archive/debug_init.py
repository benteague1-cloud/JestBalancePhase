from game_logic import TexasHoldemGame
import traceback

try:
    print("Attempting to initialize TexasHoldemGame...")
    game = TexasHoldemGame()
    print("Success!")
    print(f"Joker Deck Size: {len(game.joker_deck.cards)}")
except Exception:
    traceback.print_exc()
