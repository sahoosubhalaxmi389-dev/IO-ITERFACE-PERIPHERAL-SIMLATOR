"""
main.py
Entry point for the I/O Interface and Peripheral Controller Simulator.

Run this file to open the graphical interface:
    python main.py
"""

try:
    from .gui import launch_gui
except ImportError:
    from gui import launch_gui


if __name__ == "__main__":
    launch_gui()
