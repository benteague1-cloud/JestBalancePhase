import os
import json
import argparse
from src.config.joker_config_manager import load_joker_deck_from_json, save_joker_deck_to_json, get_available_jokers

CONFIG_DIR = os.path.join(os.path.dirname(__file__), 'joker_configs')

def list_decks():
    """Returns a list of available deck config files."""
    if not os.path.exists(CONFIG_DIR):
        return []
    return [f for f in os.listdir(CONFIG_DIR) if f.endswith('.json')]

def validate_deck(filename):
    """
    Validates a deck configuration file.
    Returns (is_valid, message).
    """
    path = os.path.join(CONFIG_DIR, filename)
    if not os.path.exists(path):
        return False, f"File not found: {path}"
    
    try:
        deck = load_joker_deck_from_json(path)
        return True, f"Valid deck with {len(deck)} cards."
    except Exception as e:
        return False, str(e)

def create_deck(name, counts):
    """
    Creates a new deck configuration.
    counts: dict of {JokerName: count}
    """
    filename = f"{name}.json"
    path = os.path.join(CONFIG_DIR, filename)
    try:
        save_joker_deck_to_json(name, counts, path)
        return True, f"Created deck '{name}' at {path}"
    except Exception as e:
        return False, str(e)

def main():
    parser = argparse.ArgumentParser(description="Manage Joker Decks")
    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # List
    subparsers.add_parser('list', help='List available decks')

    # Validate
    val_parser = subparsers.add_parser('validate', help='Validate a deck file')
    val_parser.add_argument('filename', help='Filename of the deck config (e.g., default.json)')

    args = parser.parse_args()

    if args.command == 'list':
        decks = list_decks()
        print("Available Decks:")
        for d in decks:
            print(f" - {d}")
    
    elif args.command == 'validate':
        valid, msg = validate_deck(args.filename)
        if valid:
            print(f"SUCCESS: {msg}")
        else:
            print(f"FAILURE: {msg}")
    
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
