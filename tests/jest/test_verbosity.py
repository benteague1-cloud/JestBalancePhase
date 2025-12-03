import unittest
from io import StringIO
from unittest.mock import patch
from src.jest.game_session import GameSession

class TestVerbosity(unittest.TestCase):
    def test_verbose_mode_toggle(self):
        """Test that verbosity levels control output (Issue #10 - Phase 3.2)"""
        
        # Test MINIMAL verbosity
        with patch('sys.stdout', new=StringIO()) as fake_out:
            session = GameSession(num_decks=2, verbosity="MINIMAL")
            
            # Log messages at different levels
            session.log("Normal Message", "NORMAL")
            session.log("Verbose Message", "VERBOSE")
            session.log("Minimal Message", "MINIMAL")
            
            output = fake_out.getvalue()
            
            # Should ONLY contain Minimal Message
            self.assertIn("Minimal Message", output)
            self.assertNotIn("Normal Message", output)
            self.assertNotIn("Verbose Message", output)

        # Test NORMAL verbosity
        with patch('sys.stdout', new=StringIO()) as fake_out:
            session = GameSession(num_decks=2, verbosity="NORMAL")
            
            session.log("Normal Message", "NORMAL")
            session.log("Verbose Message", "VERBOSE")
            session.log("Minimal Message", "MINIMAL")
            
            output = fake_out.getvalue()
            
            # Should contain Minimal and Normal
            self.assertIn("Minimal Message", output)
            self.assertIn("Normal Message", output)
            self.assertNotIn("Verbose Message", output)

        # Test VERBOSE verbosity
        with patch('sys.stdout', new=StringIO()) as fake_out:
            session = GameSession(num_decks=2, verbosity="VERBOSE")
            
            session.log("Normal Message", "NORMAL")
            session.log("Verbose Message", "VERBOSE")
            session.log("Minimal Message", "MINIMAL")
            
            output = fake_out.getvalue()
            
            # Should contain ALL
            self.assertIn("Minimal Message", output)
            self.assertIn("Normal Message", output)
            self.assertIn("Verbose Message", output)

if __name__ == '__main__':
    unittest.main()
