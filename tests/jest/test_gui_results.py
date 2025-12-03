import unittest
import tkinter as tk
from tkinter import ttk
from unittest.mock import MagicMock, patch
from src.gui.simulation_control_gui import SimulationControlGUI

class TestGUIResults(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.gui = SimulationControlGUI(self.root)

    def tearDown(self):
        self.root.destroy()

    def test_results_tab_exists(self):
        """
        Verify that the Results tab is added to the notebook.
        """
        # We expect a notebook with at least 2 tabs (Control, Results)
        # Currently it might only have Control.
        
        # We need to check if "Results" tab exists.
        # The notebook is self.gui.notebook (we assume, need to check implementation)
        
        # Let's check the tabs
        tabs = self.gui.notebook.tabs()
        tab_titles = [self.gui.notebook.tab(t, "text") for t in tabs]
        
        self.assertIn("Results", tab_titles)

    def test_update_results_display(self):
        """
        Verify that update_results_display populates the results tab.
        """
        # Mock history
        history = [
            {"winner": "Alice", "agent_type": "RandomAgent", "agent_name": "Alice"},
            {"winner": "Bob", "agent_type": "CustomAgent", "agent_name": "Bob"}
        ]
        
        # Mock GameSession to return this history
        # The GUI usually runs a thread and then updates.
        # We want to test the method that updates the UI given some data.
        
        # Let's assume we add a method `display_simulation_results(history)` to GUI.
        
        if not hasattr(self.gui, '_display_results_impl'):
            self.fail("GUI missing _display_results_impl method")
            
        # Call the implementation directly to avoid mainloop issues with .after()
        self.gui._display_results_impl(history)
        
        # Check if the text widget or treeview in Results tab contains "Alice" and "Bob"
        # We need to know the widget structure.
        # Let's assume there's a text widget self.gui.results_text
        
        if hasattr(self.gui, 'results_text'):
            content = self.gui.results_text.get("1.0", tk.END)
            self.assertIn("Alice", content)
            self.assertIn("Bob", content)
        else:
            self.fail("GUI missing results_text widget")

if __name__ == '__main__':
    unittest.main()
