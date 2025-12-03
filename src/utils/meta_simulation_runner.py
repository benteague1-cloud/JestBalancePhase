import sys
import os

# Allow running directly from src/utils
if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

import time
import csv
import json
import os
from collections import Counter
from src.jest.game_session import GameSession

class MetaSimulationRunner:
    def __init__(self, num_games=100, num_decks=2, players=["P1", "P2", "P3", "P4", "P5"]):
        self.num_games = num_games
        self.num_decks = num_decks
        self.players = players
        self.results = []
        self.start_time = 0
        self.end_time = 0

    def run_simulation(self):
        """
        Runs the specified number of games.
        """
        print(f"Starting Meta-Simulation: {self.num_games} games...")
        self.start_time = time.time()
        
        for i in range(self.num_games):
            if (i + 1) % 100 == 0:
                print(f"Processing game {i + 1}/{self.num_games}...")
                
            session = GameSession(num_decks=self.num_decks)
            
            # Suppress print output for speed? 
            # Ideally yes, but GameSession prints. 
            # For now, we let it print or we'd need to modify GameSession to be quiet.
            # Let's assume for high perf we might want to silence it, but for now we keep it simple.
            
            session.start_game(self.players)
            final_scores = session.run_finale()
            
            # Record Data
            game_data = {
                "game_id": i + 1,
                "scores": final_scores,
                "winner": max(final_scores, key=final_scores.get),
                "winning_score": max(final_scores.values())
            }
            self.results.append(game_data)
            
        self.end_time = time.time()
        print(f"Simulation Complete in {self.end_time - self.start_time:.2f} seconds.")

    def export_results(self, filename="meta_sim_results.json"):
        """
        Exports results to a JSON file.
        """
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"Results exported to {filename}")

    def print_summary(self):
        """
        Prints a summary of the simulation.
        """
        total_games = len(self.results)
        if total_games == 0:
            print("No results to summarize.")
            return

        winners = [r['winner'] for r in self.results]
        winner_counts = Counter(winners)
        
        avg_winning_score = sum(r['winning_score'] for r in self.results) / total_games
        
        print("\n=== Meta-Simulation Summary ===")
        print(f"Total Games: {total_games}")
        print(f"Time Taken: {self.end_time - self.start_time:.2f}s")
        print(f"Avg Winning Score: {avg_winning_score:.2f}")
        print("Win Counts:")
        for p, count in winner_counts.items():
            print(f"  {p}: {count} ({count/total_games*100:.1f}%)")

if __name__ == "__main__":
    # Example usage
    runner = MetaSimulationRunner(num_games=10)
    runner.run_simulation()
    runner.print_summary()
