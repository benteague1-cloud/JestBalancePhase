import csv

class SimulationAnalyzer:
    def __init__(self, game_history, agent_registry=None):
        """
        Analyzes simulation results.
        
        Args:
            game_history (list): List of dicts containing game results.
            agent_registry (dict, optional): Map of agent_name -> Agent object/config.
        """
        self.history = game_history
        self.agent_registry = agent_registry or {}

    def export_to_csv(self, filepath):
        """
        Exports the game history to a CSV file.
        
        Args:
            filepath (str): Path to the output CSV file.
        """
        if not self.history:
            return
            
        # Determine fields from the first record, plus any standard ones we want
        # We want to flatten the structure a bit if possible, but for now let's just dump the dict keys
        # The history dicts have keys like: hand_number, winner, agent_name, agent_type, results
        
        fieldnames = list(self.history[0].keys())
        
        with open(filepath, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for row in self.history:
                writer.writerow(row)

    def calculate_win_rates(self):
        """
        Calculates win rates for each agent.
        
        Returns:
            dict: {agent_name: {'wins': int, 'total': int, 'win_rate': float}}
        """
        stats = {}
        total_games = len(self.history)
        
        if total_games == 0:
            return stats
            
        # Initialize stats for all agents seen in history
        # We assume history contains 'agent_name' for the winner.
        # Ideally we'd know all participants, but for now let's track winners.
        # Wait, win rate = wins / games_played.
        # If we only have history of winners, we assume all agents played all games?
        # Or we track participation?
        # For the current simulation (GameSession), the same agents play all 5 hands + finale.
        # But if we run multiple sessions, agents might change?
        # Let's assume for now we are analyzing a batch where the set of agents is constant 
        # OR we just calculate "Wins" and "Win Rate" based on total games in the history.
        
        # Let's count wins first.
        for game in self.history:
            winner = game.get('winner')
            if winner:
                if winner not in stats:
                    stats[winner] = {'wins': 0, 'total': 0}
                stats[winner]['wins'] += 1
                
        # If we want true win rate, we need to know how many games each agent played.
        # If the history doesn't store participants, we might assume all agents in registry played?
        # Or just use total_games if it's a fixed pool.
        # Let's assume total_games for now as per the test case.
        
        for agent in stats:
            stats[agent]['total'] = total_games # Simplified assumption
            stats[agent]['win_rate'] = stats[agent]['wins'] / total_games
            
        return stats

    def analyze_parameter_correlations(self, parameter_name):
        """
        Correlates a specific agent parameter with win counts.
        
        Args:
            parameter_name (str): The attribute to check (e.g., 'aggression').
            
        Returns:
            dict: {param_value: {'wins': int, 'total': int}}
        """
        correlations = {}
        
        for game in self.history:
            winner = game.get('winner')
            if not winner:
                continue
                
            # Look up agent
            agent = self.agent_registry.get(winner)
            if not agent:
                continue
                
            # Get parameter value
            # Handle both object attributes and dict keys (if config dict passed)
            val = None
            if hasattr(agent, parameter_name):
                val = getattr(agent, parameter_name)
            elif isinstance(agent, dict):
                val = agent.get(parameter_name)
            
            if val is not None:
                if val not in correlations:
                    correlations[val] = {'wins': 0}
                correlations[val]['wins'] += 1
                
        return correlations
