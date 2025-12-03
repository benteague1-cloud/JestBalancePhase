from src.core.game_logic import TexasHoldemGame
from src.core.game_components import Deck, JokerDeck
from src.jest.portfolio_evaluator import PortfolioEvaluator
from src.config.game_config import ECONOMY, SCORING_CONFIG
from src.jest.agents import RandomAgent

import random

class GameSession:
    def __init__(self, num_decks=2, joker_deck_list=None, seed=None, verbosity="NORMAL"):
        """
        Manages a full session of Jest (5 hands + Finale).
        Maintains the persistent 'Shoe' (Main Deck) and 'Joker Shoe'.
        """
        if seed is not None:
            random.seed(seed)
            
        self.num_decks = num_decks
        
        # Initialize Persistent Main Shoe
        self.main_shoe = Deck(num_decks=num_decks)
        self.main_shoe.shuffle()
        
        self.joker_shoe = None # Will be initialized on first hand or passed in
        self.joker_deck_list = joker_deck_list

        self.burnt_pile = []
        self.player_collections = {} # name -> list of cards
        self.player_hand_vp = {} # name -> int (VP)
        self.game_history = []
        self.agents = {} # name -> Agent instance
        self.verbosity = verbosity
        
        # Verbosity Levels Map
        self.VERBOSITY_LEVELS = {
            "MINIMAL": 1,
            "NORMAL": 2,
            "VERBOSE": 3
        }

    def log(self, message, level="NORMAL"):
        """
        Logs a message if the current verbosity allows it.
        """
        current_level_val = self.VERBOSITY_LEVELS.get(self.verbosity, 2)
        msg_level_val = self.VERBOSITY_LEVELS.get(level, 2)
        
        if current_level_val >= msg_level_val:
            print(message)

    def start_game(self, player_config, human_input_callback=None, view_update_callback=None):
        """
        Starts a new 5-hand game session.
        Args:
            player_config (list): List of dicts [{'name': 'P1', 'type': 'Random'}, ...]
            human_input_callback (func): Callback for HumanAgent.
            view_update_callback (func): Callback to visualize game state.
        """
        player_names = [p['name'] for p in player_config]
        self.player_collections = {name: [] for name in player_names}
        self.player_hand_vp = {name: 0 for name in player_names}  # Track hand VP
        
        # Initialize Agents
        self.agents = {}
        for p_conf in player_config:
            name = p_conf['name']
            p_type = p_conf['type']
            
            if p_type == 'Human':
                from src.jest.agents import HumanAgent
                self.agents[name] = HumanAgent(name, human_input_callback)
            else:
                self.agents[name] = RandomAgent(name)
        
        # Give starting collection (2 cards)
        for name in player_names:
            for _ in range(ECONOMY["STARTING_COLLECTION_SIZE"]):
                if self.main_shoe.cards_remaining() > 0:
                    card = self.main_shoe.deal_card()
                    self.player_collections[name].append(card)
        
        self.log(f"Starting Game Session with {len(player_names)} players.", "NORMAL")
        
        self.current_hand_number = 0
        for hand_num in range(1, 6):
            self.current_hand_number = hand_num
            self.log(f"\n=== Starting Hand {hand_num} ===", "NORMAL")
            self.run_hand(hand_num, player_names, view_update_callback)
            
        self.run_finale()

    def run_hand(self, hand_num, player_names, view_update_callback=None):
        # Initialize VP tracking for these players if not present (Safety check)
        for name in player_names:
            if name not in self.player_hand_vp:
                self.player_hand_vp[name] = 0

        # Create the game instance, injecting our persistent shoes
        game = TexasHoldemGame(
            num_decks=self.num_decks, 
            deck=self.main_shoe,
            joker_deck=self.joker_shoe,
            joker_deck_list=self.joker_deck_list # Pass the config list if shoe is None
        )
        
        # If this is the first hand and we didn't have a joker shoe, capture it
        if self.joker_shoe is None:
            self.joker_shoe = game.joker_deck
            
        # Add players and inject their Agents
        for name in player_names:
            game.add_player(name)
            # Manually inject agent and collection
            player = game.players[-1]
            player.agent = self.agents[name]
            player.collection = self.player_collections[name]

        # Initial View Update
        if view_update_callback:
            # Construct a basic game state for visualization
            state = {
                'community_cards': [str(c) for c in game.community_cards],
                'pot': [f"{str(c)} (FD)" if hasattr(c, 'face_up') and not c.face_up else str(c) for c in game.pot],
                'players': []
            }
            for p in game.players:
                state['players'].append({
                    'name': p.name,
                    'hand': [str(c) for c in p.hand],
                    'collection_size': len(p.collection)
                })
            view_update_callback(state)

        game.play_full_hand()
        
        # Log Game State (Showdown)
        self.log(self.get_game_state_text(game), "NORMAL")
        
        # Final View Update (after hand)
        if view_update_callback:
            state = {
                'community_cards': [str(c) for c in game.community_cards],
                'pot': [str(c) for c in game.pot],
                'players': []
            }
            for p in game.players:
                state['players'].append({
                    'name': p.name,
                    'hand': [str(c) for c in p.hand],
                    'collection_size': len(p.collection)
                })
            view_update_callback(state)
        
        # Determine winner (populates results)
        winner_name, winner_hand, results = game.determine_winner()
        
        # Award Hand VP to winner
        self.player_hand_vp[winner_name] += SCORING_CONFIG["HAND_WIN_VP"]
        
        agent_type = type(self.agents[winner_name]).__name__
        self.log(f"Hand Winner: {winner_name} ({agent_type}) with {winner_hand}", "NORMAL")
        self.log(f"  +{SCORING_CONFIG['HAND_WIN_VP']} VP (Total: {self.player_hand_vp[winner_name]} VP)", "NORMAL")
        
        # Harvest cards
        self.harvest_cards(game, winner_name, results)
        
        # Track history
        self.game_history.append({
            "hand_number": hand_num,
            "winner": winner_name,
            "agent_name": winner_name,  # Track agent name (same as player name)
            "agent_type": agent_type,
            "results": results
        })

    def harvest_cards(self, game, winner_name, results):
        """
        Collects cards from the board and players.
        """
        # 1. Identify Winner and Runner-Up
        winner_data = results[0]
        runner_up_data = results[1] if len(results) > 1 else None
        
        winner_name = winner_data[0]
        runner_up_name = runner_up_data[0] if runner_up_data else None
        
        # 2. Winner Picks (Simulated Smart Picks)
        rank_map = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, 
                    "10": 10, "Jack": 11, "Queen": 12, "King": 13, "Ace": 14}
        
        available_board = list(game.community_cards)
        available_board.sort(key=lambda c: rank_map.get(c.rank, 0), reverse=True)
        
        picks_allowed = ECONOMY["WINNER_BOARD_PICKS"]
        winner_picks = []
        for _ in range(picks_allowed):
            if available_board:
                card = available_board.pop(0)
                winner_picks.append(card)
        
        self.player_collections[winner_name].extend(winner_picks)
        
        # (NEW) Winner takes the Pot
        if hasattr(game, 'pot') and game.pot:
            self.player_collections[winner_name].extend(game.pot)
        
        # 3. Runner-Up Picks
        if runner_up_name:
            picks_allowed = ECONOMY["RUNNER_UP_BOARD_PICKS"]
            runner_picks = []
            for _ in range(picks_allowed):
                if available_board:
                    card = available_board.pop(0)
                    runner_picks.append(card)
            self.player_collections[runner_up_name].extend(runner_picks)
            
        # 4. Burn the rest of the board
        self.burnt_pile.extend(available_board)
        
        # 5. Burn all player hole cards (that weren't folded/collected)
        # Note: FOLDED cards are already in collections.
        # We need to check if they are still in hand.
        for player in game.players:
            if player.hand: # Only burn if still in hand (not folded)
                self.burnt_pile.extend(player.hand)

    def run_finale(self):
        """
        Executes the Finale: Scoring the collections.
        Calculates total scores and determines session winner.
        """
        self.log("\n=== RUNNING FINALE ===", "NORMAL")
        evaluator = PortfolioEvaluator()
        
        finale_scores = {}
        self.final_results = {}
        
        for player_name, collection in self.player_collections.items():
            agent_type = type(self.agents[player_name]).__name__
            self.log(f"\nEvaluating {player_name} ({agent_type})'s Collection ({len(collection)} cards):", "VERBOSE")
            
            finale_score, breakdown = evaluator.evaluate_collection(collection)
            
            # Apply Multiplier
            finale_score = int(finale_score * SCORING_CONFIG["FINALE_MULTIPLIER"])
            
            finale_scores[player_name] = finale_score
            
            # Calculate total score = hand VP + finale score
            hand_vp = self.player_hand_vp.get(player_name, 0)
            total_score = hand_vp + finale_score
            
            # Store final results
            self.final_results[player_name] = {
                'agent_name': player_name,  # Track agent name
                'agent_type': agent_type,
                'hand_vp': hand_vp,
                'finale_score': finale_score,
                'total_score': total_score,
                'breakdown': breakdown
            }
            
            self.log(f"Finale Score: {finale_score}", "VERBOSE")
            self.log(f"Hand VP: {hand_vp}", "VERBOSE")
            self.log(f"Total Score: {total_score}", "NORMAL")
            for item in breakdown:
                self.log(f"  - {item['hand']} ({item['score']}): {item['cards']}", "VERBOSE")
        
        # Determine session winner (highest total score)
        self.session_winner = max(self.final_results.items(), 
                                  key=lambda x: x[1]['total_score'])[0]
        winner_total = self.final_results[self.session_winner]['total_score']
        winner_agent = self.final_results[self.session_winner]['agent_type']
        
        self.log(f"\n{'='*60}", "MINIMAL")
        self.log(f"🏆 SESSION WINNER: {self.session_winner} ({winner_agent})", "MINIMAL")
        self.log(f"   Total Score: {winner_total}", "MINIMAL")
        self.log(f"{'='*60}", "MINIMAL")
        
        return finale_scores

    def get_game_state_text(self, game):
        """
        Returns a text-table representation of the current game state.
        """
        lines = []
        lines.append("=== Game State Table ===")
        
        # Community Cards
        comm_str = ", ".join(str(c) for c in game.community_cards)
        lines.append(f"Community: [{comm_str}]")
        
        # Pot
        pot_items = []
        for c in game.pot:
            s = str(c)
            if hasattr(c, 'face_up') and not c.face_up:
                s += " (FD)"
            pot_items.append(s)
        pot_str = ", ".join(pot_items)
        lines.append(f"Pot:       [{pot_str}]")
        
        # Players Table
        lines.append("-" * 60)
        lines.append(f"{'Name':<10} | {'Hand':<20} | {'Collection':<10} | {'Hole Joker':<15}")
        lines.append("-" * 60)
        
        for player in game.players:
            hand_str = ", ".join(str(c) for c in player.hand)
            coll_len = len(player.collection)
            joker_str = str(player.hole_joker) if player.hole_joker else "None"
            
            lines.append(f"{player.name:<10} | {hand_str:<20} | {coll_len:<10} | {joker_str:<15}")
            
        lines.append("-" * 60)
        return "\n".join(lines)

