from game_logic import TexasHoldemGame

def verify_fix():
    print("Initializing Game with 2 decks (default)...")
    # Use 2 decks (104 cards) - default
    game = TexasHoldemGame()
    game.add_player("Test Player 1")
    game.add_player("Test Player 2")
    game.add_player("Test Player 3")
    game.add_player("Test Player 4")
    game.add_player("Test Player 5")
    
    print("Running 5 hands WITHOUT intermediate resets...")
    
    # Reset once at the start (simulating i=0)
    game.reset_deck()
    
    for i in range(5):
        game.play_full_hand()
        
        # Check if players have cards
        p1_hand = game.players[0].hand
        if len(p1_hand) != 2:
            print(f"FAIL: Hand {i+1} - Player 1 has {len(p1_hand)} cards (expected 2)")
            return
            
        # Check if community cards are dealt
        if len(game.community_cards) != 5:
             print(f"FAIL: Hand {i+1} - Community has {len(game.community_cards)} cards (expected 5)")
             return
             
        winner, hand_type = game.determine_winner()
        print(f"Hand {i+1}: Winner={winner}, Type={hand_type}")
        
        if hand_type == "Invalid Hand":
            print(f"FAIL: Hand {i+1} resulted in Invalid Hand")
            return
            
        # Check remaining cards
        remaining = game.deck.cards_remaining()
        print(f"  Cards remaining: {remaining}")

    print("SUCCESS: All 5 hands played correctly with a single shuffle of 2 decks.")

if __name__ == "__main__":
    verify_fix()
