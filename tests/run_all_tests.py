import unittest
import os
import sys
import argparse

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def run_all_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Discover and load all tests from the 'tests' directory
    # The start_dir is the directory where tests are located
    # The pattern is the file pattern to search for tests
    # The top_level_dir is the project root, which is one level up from 'tests'
    tests = loader.discover(start_dir=os.path.dirname(__file__),
                            pattern='test_*.py',
                            top_level_dir=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    suite.addTests(tests)

    runner = unittest.TextTestRunner(verbosity=2)
    print("\n==========================================================")
    print("=== Running Comprehensive Test Suite for Jest Engine ===")
    print("==========================================================")
    result = runner.run(suite)

    if result.wasSuccessful():
        print("\n[SUCCESS] All tests passed! The engine is solid and reliable.")
    else:
        print("\n[FAILURE] One or more tests failed. Please review the errors above.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run tests and interactive simulation.')
    parser.add_argument('--interactive', action='store_true', help='Run the interactive simulation.')
    args = parser.parse_args()

    if args.interactive:
        from tests.test_integration import run_interactive_simulation
        # === NEW INTERACTIVE SIMULATION LOOP ===
        print("\n==========================================================")
        print("===      ENTERING INTERACTIVE SIMULATION MODE      ===")
        print("==========================================================")
        while True:
            choice = input("Run a 2-player simulation? (y/n): ").strip().lower()
            if choice == 'y':
                run_interactive_simulation()
            elif choice == 'n':
                print("Exiting.")
                break
            else:
                print("Invalid choice. Please enter 'y' or 'n'.")
        # === END NEW LOOP ===
    else:
        run_all_tests()
