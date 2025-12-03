import tkinter as tk
from tkinter import ttk, scrolledtext, simpledialog, messagebox
import threading
import os
import json
import glob
from src.config.joker_deck_constructor import create_joker_deck, DEFAULT_DECK_CONFIG
from master_joker_deck import THE_JOKER_DECK
from joker_config_manager import save_joker_deck_to_json, delete_joker_deck
from src.core.game_logic import TexasHoldemGame

class SimulationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Poker Simulation Configurator")
        self.root.geometry("600x750") # Increased height
        
        self.config_vars = {}
        self.deck_name_var = tk.StringVar(value="Custom")
        self.create_widgets()
        
    def load_deck_config(self, event=None):
        selected_deck = self.deck_selector.get()
        if not selected_deck:
            return
            
        # Find the file
        config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
        filepath = os.path.join(config_dir, selected_deck + ".json")
        
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    config = json.load(f)
                
                # Update spinboxes - iterate over ALL vars
                for name, var in self.config_vars.items():
                    if name in config:
                        var.set(config[name])
                    else:
                        var.set(0) # Reset to 0 if not in this specific config
                
                self.log(f"Loaded configuration: {selected_deck}")
                self.deck_name_var.set(selected_deck)
                self.update_total_jokers() # Update the count label
                
            except Exception as e:
                self.log(f"Error loading config: {e}")

    def new_deck(self):
        self.deck_selector.set('')
        self.deck_name_var.set("Custom")
        for var in self.config_vars.values():
            var.set(0)
        self.log("Started new deck configuration.")
        self.update_total_jokers() # Update the count label

    def refresh_deck_list(self):
        config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
        deck_files = glob.glob(os.path.join(config_dir, "*.json"))
        deck_names = [os.path.splitext(os.path.basename(f))[0] for f in deck_files]
        self.deck_selector['values'] = deck_names

    def save_deck(self):
        current_selection = self.deck_selector.get()
        
        # If no selection or "Custom", ask for a name
        if not current_selection:
            deck_name = simpledialog.askstring("Save Deck", "Enter a name for this deck configuration:")
            if not deck_name:
                return
        else:
            # If existing selection, confirm overwrite or ask for new name? 
            # Let's keep it simple: if selected, we are editing THAT deck.
            # But maybe user wants to "Save As". 
            # Let's ask for name, pre-filled with current selection.
            deck_name = simpledialog.askstring("Save Deck", "Enter name (leave same to overwrite):", initialvalue=current_selection)
            if not deck_name:
                return

        # Build config dict (only include non-zero counts to keep JSON clean, or all? 
        # User asked to "include all jokers in joker amount GUI", but for storage, 
        # storing only non-zero is usually better. However, to be safe and explicit, 
        # let's store what they see. Actually, standard is usually sparse storage.
        # Let's store sparse to keep files readable, but the GUI handles 0s correctly now.)
        counts_dict = {}
        for name, var in self.config_vars.items():
            count = var.get()
            if count > 0:
                counts_dict[name] = count
        
        config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
            
        filepath = os.path.join(config_dir, deck_name + ".json")
        
        # Check overwrite if name changed or if it's a new file
        if os.path.exists(filepath):
            if not messagebox.askyesno("Confirm Overwrite", f"Deck '{deck_name}' already exists. Overwrite?"):
                return

        try:
            save_joker_deck_to_json(deck_name, counts_dict, filepath)
            self.log(f"Saved deck: {deck_name}")
            self.refresh_deck_list()
            self.deck_selector.set(deck_name)
            self.deck_name_var.set(deck_name)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save deck: {e}")

    def delete_deck(self):
        selected_deck = self.deck_selector.get()
        if not selected_deck:
            return

        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete deck '{selected_deck}'?"):
            return

        config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
        filepath = os.path.join(config_dir, selected_deck + ".json")
        
        try:
            delete_joker_deck(filepath)
            self.log(f"Deleted deck: {selected_deck}")
            self.refresh_deck_list()
            self.deck_selector.set('')
            self.new_deck() # Reset UI
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete deck: {e}")

    def create_widgets(self):
        # --- Deck Selection ---
        select_frame = ttk.LabelFrame(self.root, text="Select Pre-configured Deck")
        select_frame.pack(fill="x", padx=10, pady=5)
        
        # Scan for JSON files
        config_dir = os.path.join(os.path.dirname(__file__), 'joker_configs')
        deck_files = glob.glob(os.path.join(config_dir, "*.json"))
        deck_names = [os.path.splitext(os.path.basename(f))[0] for f in deck_files]
        
        self.deck_selector = ttk.Combobox(select_frame, values=deck_names, state="readonly")
        self.deck_selector.pack(side="left", padx=5, pady=5, fill="x", expand=True)
        self.deck_selector.bind("<<ComboboxSelected>>", self.load_deck_config)
        
        # Management Buttons
        btn_frame = ttk.Frame(select_frame)
        btn_frame.pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="New", command=self.new_deck, width=6).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Save", command=self.save_deck, width=6).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Delete", command=self.delete_deck, width=6).pack(side="left", padx=2)

        # --- Configuration Section ---
        config_frame = ttk.LabelFrame(self.root, text="Deck Configuration (Joker Counts)")
        config_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # (NEW) Live Joker Count Label
        self.total_jokers_label = ttk.Label(config_frame, text="Total Jokers: 0")
        self.total_jokers_label.pack(anchor="ne", padx=10)
        
        # Add a canvas and scrollbar for the list of jokers
        canvas = tk.Canvas(config_frame)
        scrollbar = ttk.Scrollbar(config_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        row = 0
        # Iterate over ALL available jokers from the master deck
        for joker in THE_JOKER_DECK:
            joker_name = joker.name
            # Default count is from DEFAULT_DECK_CONFIG if present, else 0
            default_count = DEFAULT_DECK_CONFIG.get(joker_name, 0)
            
            ttk.Label(scrollable_frame, text=joker_name).grid(row=row, column=0, padx=5, pady=2, sticky="w")
            
            var = tk.IntVar(value=default_count)
            self.config_vars[joker_name] = var
            
            spin = ttk.Spinbox(scrollable_frame, from_=0, to=20, textvariable=var, width=5, command=self.update_total_jokers)
            spin.grid(row=row, column=1, padx=5, pady=2)
            # Bind key release to update on typing too
            spin.bind("<KeyRelease>", lambda e: self.update_total_jokers())
            
            row += 1
            
        # --- Simulation Controls ---
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(control_frame, text="Number of Games:").pack(side="left", padx=5)
        self.num_games_var = tk.IntVar(value=100)
        ttk.Entry(control_frame, textvariable=self.num_games_var, width=8).pack(side="left", padx=5)
        
        self.run_btn = ttk.Button(control_frame, text="Run Simulation", command=self.start_simulation)
        self.run_btn.pack(side="left", padx=20)
        
        # --- Output Area ---
        output_frame = ttk.LabelFrame(self.root, text="Simulation Output")
        output_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=15)
        self.output_text.pack(fill="both", expand=True, padx=5, pady=5)
        
    def update_total_jokers(self):
        total = 0
        for var in self.config_vars.values():
            try:
                total += var.get()
            except:
                pass # Ignore empty/invalid inputs
        self.total_jokers_label.config(text=f"Total Jokers: {total}")
        
    def log(self, message):
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        
    def start_simulation(self):
        self.run_btn.config(state="disabled")
        self.output_text.delete(1.0, tk.END)
        self.log("Starting simulation...")
        
        # Run in a separate thread to keep GUI responsive
        thread = threading.Thread(target=self.run_simulation_logic)
        thread.start()
        
    def run_simulation_logic(self):
        try:
            # 1. Build Config
            custom_config = {name: var.get() for name, var in self.config_vars.items()}
            self.log(f"Configuration: {custom_config}")
            
            # 2. Create Deck
            deck_list = create_joker_deck(custom_config)
            self.log(f"Deck created with {len(deck_list)} cards.")
            
            if not deck_list:
                self.log("Error: Deck is empty!")
                self.root.after(0, lambda: self.run_btn.config(state="normal"))
                return

            # 3. Run Games
            num_games = self.num_games_var.get()
            
            # Initialize Stats Collection
            from simulation_stats import SimulationStats
            stats = SimulationStats()
            
            # Initialize game engine
            # Use 2 decks (default) to support playing 5 hands without resetting
            game = TexasHoldemGame(joker_deck_list=deck_list)
            # Add dummy players
            for i in range(5):
                game.add_player(f"Player {i+1}")
                
            self.log(f"Running {num_games} games with 5 players...")
            
            for i in range(num_games):
                if i % 5 == 0:
                    game.reset_deck() # Reset every 5 hands
                game.play_full_hand()
                # (MODIFIED) Unpack the new 3-element return
                winner_name, hand_type, all_results = game.determine_winner()
                
                # Record stats
                stats.record_game(game, winner_name, hand_type, all_results)
                
                # Optional: Log every 10th game or so to show progress
                if (i+1) % 10 == 0:
                     self.log(f"Game {i+1}/{num_games} finished.")
            
            # 4. Report Results
            self.log("\n--- Results ---")
            summary = stats.get_summary()
            
            for player, data in summary["players"].items():
                self.log(f"{player}: {data['wins']} wins ({data['win_rate']}) - Fav: {data['favorite_hand']}")
                
            self.log("\n--- Hand Type Statistics ---")
            self.log(f"{'Hand Type':<25} | {'Count':<10} | {'Wins':<8} | {'Win Rate':<10}")
            self.log("-" * 65)
            
            # Sort by frequency (count) descending
            sorted_hands = sorted(summary["hand_stats"].items(), key=lambda x: x[1]['count'], reverse=True)
            
            for hand_type, data in sorted_hands:
                self.log(f"{hand_type:<25} | {data['count']:<10} | {data['wins']:<8} | {data['win_rate']:<10}")
                
            # 5. Export Data
            deck_name = self.deck_name_var.get()
            json_path = stats.export_to_json(deck_name=deck_name)
            csv_path = stats.export_to_csv(deck_name=deck_name)
            self.log(f"\nSaved results to:\n{json_path}\n{csv_path}")
            self.log("\nSimulation Complete.")
            
        except Exception as e:
            self.log(f"Error during simulation: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.root.after(0, lambda: self.run_btn.config(state="normal"))

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulationGUI(root)
    root.mainloop()
