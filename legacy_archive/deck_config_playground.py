from Joker_deck_constructor import create_joker_deck
from game_logic import TexasHoldemGame

def test_custom_deck():
    print("--- Testing Custom Deck Configuration ---")
    
    # 1. Define a custom configuration
    custom_config = {
        "WildFyre": 5,
        "7 is Heaven": 0,
        "Pair-up": 10
    }
    print(f"Requested Config: {custom_config}")
    
    # 2. Create the deck list
    custom_deck_list = create_joker_deck(custom_config)
    print(f"Created Deck Size: {len(custom_deck_list)}")
    
    # 3. Verify contents
    counts = {}
    for card in custom_deck_list:
        if card.name in counts:
            counts[card.name] += 1
        else:
            counts[card.name] = 1
            
    print(f"Actual Deck Counts: {counts}")
    
    # 4. Initialize Game with this deck
    game = TexasHoldemGame(joker_deck_list=custom_deck_list)
    print("Game initialized successfully with custom deck.")
    print(f"Game Joker Deck Size: {len(game.joker_deck.cards)}")

if __name__ == "__main__":
    test_custom_deck()
