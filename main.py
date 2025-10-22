"""
main.py
--------

Entry point for the Advanced GUI Music Player.  This script creates the Tkinter
application, instantiates the GUI class from `gui.py`, and starts the main loop.

Run this file directly (e.g., `python main.py`) to launch the music player.
"""

import tkinter as tk

from gui import MusicPlayerGUI


def main() -> None:
    root = tk.Tk()
    app = MusicPlayerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()