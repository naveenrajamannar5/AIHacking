"""Command-line interface entry point."""
import sys
from scripts.bountybot import app

if __name__ == "__main__":
    sys.exit(app()) 