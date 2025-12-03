import sys
import os

# Add project root to sys.path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.append(project_root)

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import glob
import json
from src.config.joker_config_manager import load_joker_deck_from_json

class SimulationControlGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Jest Simulation Control System")
        self.root.geometry("1200x800")
        
        # Initialize Data
        self.custom_agents = [] # List of dicts: {'name': str, 'config': dict}
        self.agent_config_dir = os.path.join(project_root, 'src', 'config', 'agent_configs')
        if not os.path.exists(self.agent_config_dir):
            os.makedirs(self.agent_config_dir)
            
        # Main Layout
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left Panel: Configuration
        self.config_frame = ttk.LabelFrame(self.main_frame, text="Configuration")
        self.config_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.create_config_panel()
        
        # Right Panel: Game View & Controls
        self.right_panel = ttk.Frame(self.main_frame)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.create_control_panel()
        self.create_control_panel()
        self.create_game_view()
        self.create_results_view()
        self.create_log_view()
        
        self.load_custom_agents()
        self.refresh_deck_list()

    def load_custom_agents(self):
        self.custom_agents = []
        files = glob.glob(os.path.join(self.agent_config_dir, "*.json"))
        for f in files:
            try:
                with open(f, 'r') as file:
                    data = json.load(file)
                    self.custom_agents.append(data)
            except Exception as e:
                print(f"Failed to load agent {f}: {e}")
        
    def create_config_panel(self):
        # Joker Deck Selection
        ttk.Label(self.config_frame, text="Joker Deck:").pack(pady=5)
        self.deck_combo = ttk.Combobox(self.config_frame, state="readonly")
        self.deck_combo.pack(pady=5)
        self.deck_combo.bind("<<ComboboxSelected>>", self.load_deck_config)
        
        # Simulation Count
        ttk.Label(self.config_frame, text="Num Simulations:").pack(pady=5)
        self.sim_count_var = tk.StringVar(value="1")
        ttk.Entry(self.config_frame, textvariable=self.sim_count_var).pack(pady=5)
        
        # Scoring Config
        ttk.Label(self.config_frame, text="--- Scoring ---").pack(pady=10)
        
        ttk.Label(self.config_frame, text="Hand VP (0-100):").pack(pady=2)
        self.hand_vp_scale = ttk.Scale(self.config_frame, from_=0, to=100, orient=tk.HORIZONTAL)
        self.hand_vp_scale.set(50)
        self.hand_vp_scale.pack(fill=tk.X, padx=5)
        
        ttk.Label(self.config_frame, text="Finale Multiplier (0.0-2.0):").pack(pady=2)
        self.finale_mult_scale = ttk.Scale(self.config_frame, from_=0.0, to=2.0, orient=tk.HORIZONTAL)
        self.finale_mult_scale.set(1.0)
        self.finale_mult_scale.pack(fill=tk.X, padx=5)
        
        # Player Management
        ttk.Label(self.config_frame, text="--- Players ---").pack(pady=10)
        self.player_configs = []
        self.player_type_combos = [] # Keep track to update values later
        
        for i in range(5):
            frame = ttk.Frame(self.config_frame)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=f"P{i+1}:").pack(side=tk.LEFT)
            
            name_var = tk.StringVar(value=f"Player {i+1}")
            ttk.Entry(frame, textvariable=name_var, width=10).pack(side=tk.LEFT, padx=2)
            
            type_combo = ttk.Combobox(frame, values=["Random", "Human"], width=10)
            type_combo.current(0)
            type_combo.pack(side=tk.LEFT, padx=2)
            
            self.player_configs.append({
                "name": name_var,
                "type": type_combo
            })
            self.player_type_combos.append(type_combo)
            
        # Agent Creator Button
        ttk.Button(self.config_frame, text="Open Agent Creator", command=self.open_agent_creator).pack(pady=15)
        
        # Delete Agent Button
        ttk.Button(self.config_frame, text="Delete Selected Agent", command=self.delete_agent_ui).pack(pady=5)

    def create_control_panel(self):
        control_frame = ttk.LabelFrame(self.right_panel, text="Controls")
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(control_frame, text="Start Simulation", command=self.start_simulation).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(control_frame, text="Pause", command=self.pause_simulation).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(control_frame, text="Stop", command=self.stop_simulation).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Label(control_frame, text="Speed:").pack(side=tk.LEFT, padx=10)
        self.speed_scale = ttk.Scale(control_frame, from_=0.1, to=2.0, orient=tk.HORIZONTAL)
        self.speed_scale.set(1.0)
        self.speed_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        ttk.Label(control_frame, text="Verbosity:").pack(side=tk.LEFT, padx=5)
        self.verbosity_combo = ttk.Combobox(control_frame, values=["MINIMAL", "NORMAL", "VERBOSE"], state="readonly", width=10)
        self.verbosity_combo.set("NORMAL")
        self.verbosity_combo.pack(side=tk.LEFT, padx=5)
        
        # Action Frame for Human Input
        self.action_frame = ttk.Frame(self.right_panel, height=50)
        self.action_frame.pack(fill=tk.X, pady=5)

    def create_game_view(self):
        self.notebook = ttk.Notebook(self.right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.game_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.game_tab, text="Game")
        
        self.game_canvas = tk.Canvas(self.game_tab, bg="darkgreen", height=400)
        self.game_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Placeholder text
        self.game_canvas.create_text(400, 200, text="Game Visualization Area", fill="white", font=("Arial", 16))

    def create_results_view(self):
        self.results_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text="Results")
        
        self.results_text = scrolledtext.ScrolledText(self.results_tab)
        self.results_text.pack(fill=tk.BOTH, expand=True)

    def create_log_view(self):
        log_frame = ttk.LabelFrame(self.right_panel, text="Simulation Log")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def update_view(self, game_state):
        """
        Updates the canvas with the current game state.
        Must be thread-safe.
        """
        self.root.after(0, lambda: self._draw_game_state(game_state))

    def _draw_game_state(self, game_state):
        self.game_canvas.delete("all")
        
        width = self.game_canvas.winfo_width()
        height = self.game_canvas.winfo_height()
        cx, cy = width / 2, height / 2
        
        # Draw Table
        self.game_canvas.create_oval(cx - 300, cy - 200, cx + 300, cy + 200, fill="#006400", outline="white", width=5)
        
        # Draw Community Cards
        community = game_state.get('community_cards', [])
        card_w, card_h = 40, 60
        start_x = cx - (len(community) * (card_w + 5)) / 2
        
        for i, card in enumerate(community):
            x = start_x + i * (card_w + 5)
            y = cy - 30
            self._draw_card(x, y, card)
            
        # Draw Pot
        pot_size = len(game_state.get('pot', []))
        self.game_canvas.create_text(cx, cy + 50, text=f"Pot: {pot_size} Cards", fill="yellow", font=("Arial", 14, "bold"))
        
        # Draw Players
        players = game_state.get('players', [])
        num_players = len(players)
        import math
        radius = 250
        
        for i, p in enumerate(players):
            angle = (2 * math.pi / num_players) * i - math.pi / 2 # Start at top
            px = cx + radius * math.cos(angle)
            py = cy + radius * math.sin(angle)
            
            # Draw Player Name
            self.game_canvas.create_text(px, py - 40, text=f"{p['name']}", fill="white", font=("Arial", 10, "bold"))
            
            # Draw Hand
            hand = p['hand']
            hx = px - (len(hand) * (card_w + 2)) / 2
            for j, card in enumerate(hand):
                self._draw_card(hx + j * (card_w + 2), py - 10, card)
                
            # Draw Collection Count
            coll_size = p['collection_size']
            self.game_canvas.create_text(px, py + 40, text=f"Coll: {coll_size}", fill="lightgreen")

    def _draw_card(self, x, y, card_str):
        # Simple rectangle representation
        self.game_canvas.create_rectangle(x, y, x + 40, y + 60, fill="white", outline="black")
        
        # Parse Rank/Suit (e.g., "Ace of Spades")
        parts = str(card_str).split(" of ")
        if len(parts) == 2:
            rank = parts[0][0] # First letter
            suit = parts[1][0] # First letter
            color = "red" if suit in ['H', 'D'] else "black"
            self.game_canvas.create_text(x + 20, y + 30, text=f"{rank}{suit}", fill=color, font=("Arial", 10, "bold"))
        else:
            self.game_canvas.create_text(x + 20, y + 30, text="?", fill="black")

    def refresh_deck_list(self):
        # Look in src/config/joker_configs
        # We need to go up from src/gui to src/config
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_dir = os.path.join(base_dir, 'config', 'joker_configs')
        
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
            
        deck_files = glob.glob(os.path.join(config_dir, "*.json"))
        deck_names = [os.path.splitext(os.path.basename(f))[0] for f in deck_files]
        
        if not deck_names:
            deck_names = ["Default"]
            
        self.deck_combo['values'] = deck_names
        if deck_names:
            self.deck_combo.current(0)

    def load_deck_config(self, event=None):
        selected = self.deck_combo.get()
        self.log(f"Selected Deck: {selected}")

    def delete_agent_ui(self):
        top = tk.Toplevel(self.root)
        top.title("Delete Agent")
        top.geometry("300x150")
        
        ttk.Label(top, text="Select Agent to Delete:").pack(pady=10)
        
        agent_names = [a['name'] for a in self.custom_agents]
        if not agent_names:
            ttk.Label(top, text="No custom agents found.").pack(pady=10)
            return
            
        combo = ttk.Combobox(top, values=agent_names, state="readonly")
        combo.pack(pady=5)
        combo.current(0)
        
        def delete():
            name = combo.get()
            # Remove file
            path = os.path.join(self.agent_config_dir, f"{name}.json")
            if os.path.exists(path):
                os.remove(path)
                self.log(f"Deleted agent: {name}")
                
            # Reload
            self.load_custom_agents()
            self.refresh_player_type_combos()
            top.destroy()
            
        ttk.Button(top, text="DELETE", command=delete).pack(pady=10)

    def refresh_player_type_combos(self):
        """Updates the player type dropdowns with custom agents."""
        base_types = ["Random", "Human"]
        custom_names = [agent['name'] for agent in self.custom_agents]
        all_types = base_types + custom_names
        
        for combo in self.player_type_combos:
            current = combo.get()
            combo['values'] = all_types
            if current not in all_types:
                combo.current(0)

    def open_agent_creator(self):
        """
        Opens a window to configure a custom agent.
        """
        top = tk.Toplevel(self.root)
        top.title("Agent Creator")
        top.geometry("500x450") # Increased height
        
        ttk.Label(top, text="Create Custom Agent", font=("Arial", 14, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(top)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Agent Name
        ttk.Label(form_frame, text="Agent Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        name_var = tk.StringVar(value=f"CustomAgent{len(self.custom_agents)+1}")
        ttk.Entry(form_frame, textvariable=name_var).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Parameters
        ttk.Label(form_frame, text="Aggression (0.0 - 1.0):").grid(row=1, column=0, sticky=tk.W, pady=5)
        agg_scale = ttk.Scale(form_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL)
        agg_scale.set(0.5)
        agg_scale.grid(row=1, column=1, sticky=tk.EW, pady=5)
        
        ttk.Label(form_frame, text="Bluff Frequency (0.0 - 1.0):").grid(row=2, column=0, sticky=tk.W, pady=5)
        bluff_scale = ttk.Scale(form_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL)
        bluff_scale.set(0.1)
        bluff_scale.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        # (NEW) Finale Focus Slider
        ttk.Label(form_frame, text="Finale Focus (0.0=Hand, 1.0=Finale):").grid(row=3, column=0, sticky=tk.W, pady=5)
        finale_scale = ttk.Scale(form_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL)
        finale_scale.set(0.6) # Default to Golden Ratio
        finale_scale.grid(row=3, column=1, sticky=tk.EW, pady=5)
        
        # (NEW) Risk Tolerance Slider
        ttk.Label(form_frame, text="Risk Tolerance (0.0=Safe, 1.0=Risky):").grid(row=4, column=0, sticky=tk.W, pady=5)
        risk_scale = ttk.Scale(form_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL)
        risk_scale.set(0.5) # Default to balanced
        risk_scale.grid(row=4, column=1, sticky=tk.EW, pady=5)
        
        # (NEW) Value Bet Threshold Slider
        ttk.Label(form_frame, text="Value Bet Threshold (0.0=Never, 1.0=Always):").grid(row=5, column=0, sticky=tk.W, pady=5)
        value_bet_scale = ttk.Scale(form_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL)
        value_bet_scale.set(0.7) # Default to moderate value betting
        value_bet_scale.grid(row=5, column=1, sticky=tk.EW, pady=5)
        
        # Save Button
        def save_agent():
            name = name_var.get()
            if not name:
                messagebox.showerror("Error", "Agent name cannot be empty.")
                return
                
            # Check for duplicate names (overwrite warning?)
            # For now, just overwrite
            
            config = {
                "aggression": agg_scale.get(),
                "bluff": bluff_scale.get(),
                "finale_focus": finale_scale.get(),
                "risk_tolerance": risk_scale.get(),
                "value_bet_threshold": value_bet_scale.get()
            }
            
            agent_data = {'name': name, 'config': config}
            
            # Save to file
            path = os.path.join(self.agent_config_dir, f"{name}.json")
            with open(path, 'w') as f:
                json.dump(agent_data, f, indent=4)
            
            self.load_custom_agents()
            self.refresh_player_type_combos()
            
            self.log(f"Saved Agent '{name}' to {path}")
            top.destroy()
            
        ttk.Button(top, text="Save Agent", command=save_agent).pack(pady=20)

    def start_simulation(self):
        self.log("Starting simulation...")
        
        # Gather Player Config
        player_config = []
        for p_data in self.player_configs:
            name = p_data['name'].get()
            p_type = p_data['type'].get()
            player_config.append({'name': name, 'type': p_type})
            
        # Get Joker Deck
        selected_deck_name = self.deck_combo.get()
        joker_deck_list = None
        
        if selected_deck_name and selected_deck_name != "Default":
            try:
                # Construct path
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                config_path = os.path.join(base_dir, 'config', 'joker_configs', f"{selected_deck_name}.json")
                joker_deck_list = load_joker_deck_from_json(config_path)
                self.log(f"Loaded Joker Deck: {selected_deck_name} ({len(joker_deck_list)} cards)")
            except Exception as e:
                self.log(f"Error loading joker deck {selected_deck_name}: {e}")
                return
        
        # Get Verbosity
        verbosity = self.verbosity_combo.get()
        
        # Update Scoring Config
        from src.config.game_config import SCORING_CONFIG
        SCORING_CONFIG["HAND_WIN_VP"] = int(self.hand_vp_scale.get())
        SCORING_CONFIG["FINALE_MULTIPLIER"] = self.finale_mult_scale.get()
        self.log(f"Scoring Config: Hand VP={SCORING_CONFIG['HAND_WIN_VP']}, Finale Mult={SCORING_CONFIG['FINALE_MULTIPLIER']:.2f}")
        
        # Run in Thread
        self.sim_thread = threading.Thread(target=self.run_game_session, args=(player_config, joker_deck_list, verbosity))
        self.sim_thread.daemon = True
        self.sim_thread.start()

    def run_game_session(self, player_config, joker_deck_list=None, verbosity="NORMAL"):
        from src.jest.game_session import GameSession
        
        try:
            session = GameSession(joker_deck_list=joker_deck_list, verbosity=verbosity)
            # Pass self.handle_human_input as the callback
            session.start_game(player_config, human_input_callback=self.handle_human_input)
            self.log("Simulation Completed.")
            
            # Display Results
            self.display_simulation_results(session.game_history)
        except Exception as e:
            self.log(f"Error in simulation: {e}")
            import traceback
            traceback.print_exc()

    def handle_human_input(self, player_name, game_state, valid_actions):
        """
        Callback from HumanAgent. Must be thread-safe.
        """
        self.log(f"ACTION REQUIRED: {player_name}")
        
        # Event to wait for UI response
        self.action_event = threading.Event()
        self.selected_action = None
        
        # Update UI in main thread
        self.root.after(0, lambda: self.show_action_controls(player_name, valid_actions))
        
        # Wait for user to click a button
        self.action_event.wait()
        
        # Hide controls
        self.root.after(0, self.hide_action_controls)
        
        return self.selected_action

    def show_action_controls(self, player_name, valid_actions):
        # Clear previous controls if any
        for widget in self.action_frame.winfo_children():
            widget.destroy()
            
        ttk.Label(self.action_frame, text=f"{player_name}'s Turn", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=10)
        
        for action in valid_actions:
            # Simple buttons for now. Complex actions (Bet amount, Exchange card) need more UI.
            # For Phase 9 MVP, we'll assume simple clicks.
            # If action is dict-like or string? The agent receives strings usually? 
            # Wait, valid_actions is a list of strings like ['CHECK', 'BET', 'FOLD']?
            # Let's check TexasHoldemGame.run_betting_round.
            # It passes `valid_actions` which is a list of STRINGS.
            
            btn = ttk.Button(self.action_frame, text=action, 
                             command=lambda a=action: self.submit_action(a))
            btn.pack(side=tk.LEFT, padx=5)
            
    def hide_action_controls(self):
        for widget in self.action_frame.winfo_children():
            widget.destroy()

    def submit_action(self, action_type):
        # Construct the action dictionary
        # For MVP, we'll default parameters for BET/EXCHANGE
        # In a real GUI, we'd pop up a dialog for Card Selection.
        
        action = {'action': action_type}
        
        if action_type == 'BET':
             # TODO: UI for card selection. For now, random or first available?
             # Let's just pick index 0 for MVP verification
             action['card_index'] = 0
             action['face_up'] = True
             
        elif action_type == 'EXCHANGE':
            action['card_index'] = 0
            
        self.selected_action = action
        self.action_event.set()

    def pause_simulation(self):
        self.log("Simulation paused.")

    def stop_simulation(self):
        self.log("Simulation stopped.")

    def log(self, message):
        # Thread-safe logging
        self.root.after(0, lambda: self._log_impl(message))
        
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)

    def display_simulation_results(self, history):
        self.root.after(0, lambda: self._display_results_impl(history))
        
    def _display_results_impl(self, history):
        # Switch to results tab
        self.notebook.select(self.results_tab)
        
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert(tk.END, "=== Simulation Results ===\n\n")
        
        # Use Analyzer
        from src.analysis.simulation_analyzer import SimulationAnalyzer
        analyzer = SimulationAnalyzer(history)
        stats = analyzer.calculate_win_rates()
        
        self.results_text.insert(tk.END, "Win Rates:\n")
        for agent, data in stats.items():
            self.results_text.insert(tk.END, f"{agent}: {data['wins']}/{data['total']} ({data['win_rate']:.1%})\n")
            
        self.results_text.insert(tk.END, "\nDetailed History:\n")
        for game in history:
             self.results_text.insert(tk.END, f"Hand {game.get('hand_number')}: Winner {game.get('winner')} ({game.get('agent_type')})\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulationControlGUI(root)
    root.mainloop()
