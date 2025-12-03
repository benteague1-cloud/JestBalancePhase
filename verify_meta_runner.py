from src.utils.meta_simulation_runner import MetaSimulationRunner

def verify_meta_runner():
    print("Initializing Meta-Simulation Runner (10 games)...")
    runner = MetaSimulationRunner(num_games=100, num_decks=1, players=["P1", "P2", "P3", "P4", "P5"]) # 1 deck for speed/chaos
    
    runner.run_simulation()
    runner.print_summary()
    runner.export_results("test_meta_results.json")

if __name__ == "__main__":
    verify_meta_runner()
