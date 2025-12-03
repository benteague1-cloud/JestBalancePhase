import json
import csv
import os
from datetime import datetime
from collections import defaultdict
from src.core.definitions import Card

class SimulationStats:
    def __init__(self):
        self.total_games = 0
        self.player_stats = defaultdict(lambda: {
            "wins": 0,
            "hands_played": 0,
            "hand_types": defaultdict(int)
        })
        # (NEW) Track global hand statistics
        self.hand_stats = defaultdict(lambda: {
            "appeared": 0,
            "won": 0
        })
        self.game_logs = []
        self.start_time = datetime.now()

    def record_game(self, game_instance, winner_name, winner_hand_type, all_results=None):
        """
        Records the result of a single game.
        (MODIFIED) Now accepts 'all_results' from game_logic.determine_winner()
        """
        self.total_games += 1
        
        # Record winner info
        self.player_stats[winner_name]["wins"] += 1
        
        # (NEW) If we have detailed results, use them for accurate stats
        if all_results:
            # all_results is a list of [name, hand_type, rank, ...]
            for p_res in all_results:
                p_name = p_res[0]
                p_hand_type = p_res[1]
                
                self.player_stats[p_name]["hands_played"] += 1
                self.player_stats[p_name]["hand_types"][p_hand_type] += 1
                
                # Global Hand Stats
                self.hand_stats[p_hand_type]["appeared"] += 1
                if p_name == winner_name:
                    self.hand_stats[p_hand_type]["won"] += 1
        else:
            # Fallback for old logic (shouldn't be hit with new game_logic)
            for player in game_instance.players:
                p_name = player.name
                self.player_stats[p_name]["hands_played"] += 1
                if p_name == winner_name:
                    self.player_stats[p_name]["hand_types"][winner_hand_type] += 1

        # Log detailed game info for CSV export
        game_record = {
            "game_id": self.total_games,
            "winner": winner_name,
            "winning_hand": winner_hand_type,
            "timestamp": datetime.now().isoformat()
        }
        self.game_logs.append(game_record)

    def get_summary(self):
        """
        Returns a dictionary summary of the simulation so far.
        """
        summary = {
            "total_games": self.total_games,
            "duration_seconds": (datetime.now() - self.start_time).total_seconds(),
            "players": {},
            "hand_stats": {} # (NEW)
        }
        
        for name, stats in self.player_stats.items():
            win_rate = (stats["wins"] / self.total_games) * 100 if self.total_games > 0 else 0
            # Safe max
            fav_hand = "None"
            if stats["hand_types"]:
                fav_hand = max(stats["hand_types"], key=stats["hand_types"].get)
                
            summary["players"][name] = {
                "wins": stats["wins"],
                "win_rate": f"{win_rate:.2f}%",
                "favorite_hand": fav_hand
            }
            
        # (NEW) Compile Hand Stats
        total_hands_dealt = self.total_games * len(self.player_stats) # Approx if players constant
        
        for hand_type, data in self.hand_stats.items():
            appeared = data["appeared"]
            won = data["won"]
            
            # Frequency: % of total hands dealt that were this type
            # Note: total_hands_dealt might be 0 initially
            freq = (appeared / total_hands_dealt * 100) if total_hands_dealt > 0 else 0
            
            # Win Rate: % of times this hand won when it appeared
            win_rate = (won / appeared * 100) if appeared > 0 else 0
            
            summary["hand_stats"][hand_type] = {
                "count": appeared,
                "frequency": f"{freq:.2f}%",
                "wins": won,
                "win_rate": f"{win_rate:.2f}%"
            }
            
        return summary

    def export_to_json(self, directory="simulation_results", deck_name="custom"):
        """
        Exports the summary to a JSON file.
        """
        if not os.path.exists(directory):
            os.makedirs(directory)
            
        # Sanitize deck name for filename
        safe_deck_name = "".join(c for c in deck_name if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_')
        filename = f"sim_summary_{safe_deck_name}_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(directory, filename)
        
        with open(filepath, 'w') as f:
            json.dump(self.get_summary(), f, indent=4)
            
        return filepath

    def export_to_csv(self, directory="simulation_results", deck_name="custom"):
        """
        Exports the detailed game logs to a CSV file.
        """
        if not os.path.exists(directory):
            os.makedirs(directory)
            
        # Sanitize deck name for filename
        safe_deck_name = "".join(c for c in deck_name if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_')
        filename = f"sim_logs_{safe_deck_name}_{self.start_time.strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(directory, filename)
        
        if not self.game_logs:
            return None
            
        keys = self.game_logs[0].keys()
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.game_logs)
            
        return filepath
