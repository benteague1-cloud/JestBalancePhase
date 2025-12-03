import os
import json
import glob
from simulation_stats import SimulationStats

def verify_deck_selection_logic():
    print("Verifying Deck Selection Logic...")
    
    # 1. Verify file scanning
    config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
    deck_files = glob.glob(os.path.join(config_dir, "*.json"))
    deck_names = [os.path.splitext(os.path.basename(f))[0] for f in deck_files]
    
    print(f"Found decks: {deck_names}")
    if "default" not in deck_names:
        print("FAIL: 'default' deck not found.")
        return
        
    # 2. Verify loading logic
    selected_deck = "default"
    filepath = os.path.join(config_dir, selected_deck + ".json")
    
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            config = json.load(f)
        print(f"Loaded 'default' config with {len(config)} joker types.")
    else:
        print(f"FAIL: Config file for '{selected_deck}' not found.")
        return

    # 3. Verify export filename generation
    stats = SimulationStats()
    # Create a dummy game record
    class MockGame:
        players = []
    stats.record_game(MockGame(), "Player 1", "Flush")
    
    test_deck_name = "Test Deck 1"
    json_path = stats.export_to_json(directory="test_results", deck_name=test_deck_name)
    
    print(f"Exported JSON to: {json_path}")
    if "Test_Deck_1" not in json_path:
         print("FAIL: Filename does not contain sanitized deck name.")
         return
         
    if os.path.exists(json_path):
        print("SUCCESS: Export file created.")
        # Clean up
        import shutil
        shutil.rmtree("test_results")
    else:
        print("FAIL: Export file was not created.")

if __name__ == "__main__":
    verify_deck_selection_logic()
