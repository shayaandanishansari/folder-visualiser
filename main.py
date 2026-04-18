#!/usr/bin/env python3
"""
Main entry point for Folder Structure Visualizer.

This module serves as the main entry point for the folder structure visualization tool.
Currently implements CLI functionality; GUI functionality planned for future releases.
"""

from core.generate import main as generate_main


if __name__ == "__main__":
    generate_main()