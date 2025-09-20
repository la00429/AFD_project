"""
Main entry point for the DFA Simulator application.

This module starts the Tkinter GUI application.
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_view import DFAView


def main():
    """Main entry point for the application."""
    try:
        # Create and run the main GUI
        app = DFAView()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
