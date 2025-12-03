import os
import json
from joker_config_manager import save_joker_deck_to_json, delete_joker_deck, load_joker_deck_from_json

TEST_FILE = "joker_configs/test_backend_deck.json"

def test_backend():
    print("Testing backend logic...")
    
    # 1. Save
    data = {"WildFyre": 5}
    save_joker_deck_to_json("test_backend_deck", data, TEST_FILE)
    if not os.path.exists(TEST_FILE):
        print("FAIL: File not created.")
        return
    print("PASS: File created.")
    
    # 2. Load
    deck = load_joker_deck_from_json(TEST_FILE)
    if len(deck) != 5 or deck[0].name != "WildFyre":
        print(f"FAIL: Loaded deck incorrect. Len: {len(deck)}")
        return
    print("PASS: Deck loaded correctly.")
    
    # 3. Delete
    delete_joker_deck(TEST_FILE)
    if os.path.exists(TEST_FILE):
        print("FAIL: File not deleted.")
        return
    print("PASS: File deleted.")
    
    print("Backend verification complete.")

if __name__ == "__main__":
    test_backend()
