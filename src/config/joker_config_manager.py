import json
import os
from src.core.master_joker_deck import THE_JOKER_DECK

def get_available_jokers():
    """Returns a list of all available joker names."""
    return [j.name for j in THE_JOKER_DECK]

def find_joker(name):
    """Helper to find a joker object by name."""
    for joker in THE_JOKER_DECK:
        if joker.name == name:
            return joker
    return None

def load_joker_deck_from_json(file_path):
    """
    Loads a joker deck configuration from a JSON file.
    Returns a list of Joker objects (with duplicates as specified).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Config file not found: {file_path}")
        
    with open(file_path, 'r') as f:
        data = json.load(f)
        
    deck = []
    for name, count in data.items():
        joker = find_joker(name)
        if not joker:
            raise ValueError(f"Unknown joker name: {name}")
            
        for _ in range(count):
            deck.append(joker)
            
    return deck

def save_joker_deck_to_json(deck_name, counts_dict, file_path):
    """
    Saves a joker deck configuration to a JSON file.
    counts_dict: { "JokerName": count }
    """
    # Validate names first
    valid_names = get_available_jokers()
    for name in counts_dict.keys():
        if name not in valid_names:
             raise ValueError(f"Unknown joker name: {name}")
             
    with open(file_path, 'w') as f:
        json.dump(counts_dict, f, indent=4)

def delete_joker_deck(file_path):
    """
    Deletes a joker deck configuration file.
    """
    if os.path.exists(file_path):
        os.remove(file_path)
    else:
        raise FileNotFoundError(f"Config file not found: {file_path}")
