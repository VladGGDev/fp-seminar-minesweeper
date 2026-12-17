"""
Entry point: python main.py [console|gui]. Reads settings.properties and starts the chosen UI.
"""
import sys

from src.main import main

if __name__ == "__main__":
    main(sys.argv[1:])
