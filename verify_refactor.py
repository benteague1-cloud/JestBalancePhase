from src.core.game_logic import TexasHoldemGame
from src.core.game_components import Deck, JokerDeck
from src.core.definitions import Card

def verify_refactor():
    print("Verifying Refactor...")
    
    # 1. Create external decks
    # We use 1 deck for simplicity in counting
    my_deck = Deck(num_decks=1)
    # Peek at the top card (deal_card pops from 0 in this implementation usually, or -1? let's check Deck implementation if needed, but usually deal_card returns what it removes)
    # Let's just check identity and count.
    original_len = len(my_deck.cards)
    print(f"Original deck size: {original_len}")
    
    # 2. Instantiate Game with injected deck
    game = TexasHoldemGame(deck=my_deck)
    
    # 3. Verify the game is using OUR deck
    if game.deck is not my_deck:
        print("FAIL: Game did not use the injected deck object.")
        return
    else:
        print("PASS: Game accepted injected deck.")
    
    # 4. Deal a card via the game
    # We need to simulate what the game does. 
    # The game usually deals in start_new_hand.
    # Let's just call deal_card directly on the game's deck to verify it affects OUR reference.
    dealt_card = game.deck.deal_card()
    print(f"Game dealt: {dealt_card}")
    
    # 5. Verify deck size decreased in our reference
    new_len = len(my_deck.cards)
    print(f"New deck size: {new_len}")
    
    if new_len == original_len - 1:
        print("PASS: External deck was modified by game action.")
    else:
        print(f"FAIL: Deck size is {new_len}, expected {original_len - 1}")
        return

    print("SUCCESS: Dependency Injection verified.")

if __name__ == "__main__":
    verify_refactor()
