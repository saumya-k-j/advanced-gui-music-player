"""
gui.py
-------

Defines the graphical user interface for the advanced music player using Tkinter.  This
module provides the `MusicPlayerGUI` class, which encapsulates all widgets and
behaviour.  The GUI interacts with the `AudioPlayer` class to control playback
and uses the `extract_metadata` function to display information about the
currently selected song.

The GUI design consists of:
 - A playlist listbox to display added songs.
 - Playback control buttons (Play/Pause, Stop, Previous, Next).
 - A volume slider to adjust output volume.
 - Labels showing the current song's title, artist and album.
 - A progress bar slider representing the current playback position; supports
   seeking when the format allows.
 - A button for adding songs via a file dialog.

An internal background thread updates the progress bar and time display
periodically without blocking the main GUI thread.  Tkinter's `after` method is
used to schedule updates on the main thread, keeping interactions smooth.
"""

from __future__ import annotations

import os
import threading
import time
from typing import List, Dict, Any

import tkinter as tk
from tkinter import ttk, filedialog

from player import AudioPlayer
from metadata import extract_metadata


class MusicPlayerGUI:
    """The main application window for the music player."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialise the GUI, create widgets and start the update thread."""
        self.root = root
        self.root.title("Advanced GUI Music Player")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        # Audio player
        self.player = AudioPlayer()

        # Playlist data structures
        self.playlist: List[str] = []  # list of file paths
        self.metadata: Dict[str, Dict[str, Any]] = {}  # file path -> metadata
        self.current_index: int = -1

        # Create UI
        self._build_ui()

        # Flag indicating whether the progress slider is currently being dragged by the user.
        # This flag is used to avoid triggering a seek operation when the slider is moved
        # programmatically during playback updates.
        self._slider_dragging: bool = False

        # Start a thread to periodically update the progress bar and handle track end
        self._update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self._update_thread.start()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """Build and lay out all the widgets for the player."""
        # Metadata labels frame
        meta_frame = tk.Frame(self.root)
        meta_frame.pack(fill='x', pady=(10, 0), padx=10)

        self.title_var = tk.StringVar(value="")
        self.artist_var = tk.StringVar(value="")
        self.album_var = tk.StringVar(value="")

        self.title_label = tk.Label(meta_frame, textvariable=self.title_var, font=("Helvetica", 12, "bold"))
        self.artist_label = tk.Label(meta_frame, textvariable=self.artist_var, font=("Helvetica", 10))
        self.album_label = tk.Label(meta_frame, textvariable=self.album_var, font=("Helvetica", 10))

        self.title_label.pack(anchor='w')
        self.artist_label.pack(anchor='w')
        self.album_label.pack(anchor='w')

        # Playlist listbox with scrollbar
        playlist_frame = tk.Frame(self.root)
        playlist_frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.playlist_listbox = tk.Listbox(playlist_frame, selectmode=tk.SINGLE)
        scrollbar = tk.Scrollbar(playlist_frame, orient='vertical', command=self.playlist_listbox.yview)
        self.playlist_listbox.config(yscrollcommand=scrollbar.set)

        self.playlist_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Bind selection event
        self.playlist_listbox.bind('<<ListboxSelect>>', self._on_select)

        # Progress bar and time label
        progress_frame = tk.Frame(self.root)
        progress_frame.pack(fill='x', padx=10)
        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_slider = ttk.Scale(progress_frame, from_=0, to=0, orient=tk.HORIZONTAL,
                                         variable=self.progress_var, command=self._on_seek)
        self.progress_slider.pack(fill='x')
        # Initially the slider is disabled until a song is selected
        self.progress_slider.state(['disabled'])
        # Bind mouse events to detect drag start and end
        self.progress_slider.bind('<Button-1>', self._start_drag)
        self.progress_slider.bind('<ButtonRelease-1>', self._end_drag)

        self.time_label = tk.Label(progress_frame, text="00:00 / 00:00")
        self.time_label.pack()

        # Control buttons
        controls_frame = tk.Frame(self.root)
        controls_frame.pack(pady=10)

        self.prev_button = tk.Button(controls_frame, text='Prev', width=6, command=self.prev_track)
        self.play_button = tk.Button(controls_frame, text='Play', width=6, command=self.play_pause)
        self.stop_button = tk.Button(controls_frame, text='Stop', width=6, command=self.stop)
        self.next_button = tk.Button(controls_frame, text='Next', width=6, command=self.next_track)

        self.prev_button.grid(row=0, column=0, padx=5)
        self.play_button.grid(row=0, column=1, padx=5)
        self.stop_button.grid(row=0, column=2, padx=5)
        self.next_button.grid(row=0, column=3, padx=5)

        # Volume slider
        volume_frame = tk.Frame(self.root)
        volume_frame.pack(fill='x', padx=10)
        tk.Label(volume_frame, text='Volume').pack(side='left')
        self.volume_slider = tk.Scale(volume_frame, from_=0, to=100, orient=tk.HORIZONTAL, command=self.change_volume)
        self.volume_slider.set(70)
        self.volume_slider.pack(fill='x', expand=True, padx=(5, 0))
        # Set initial volume
        self.player.set_volume(self.volume_slider.get() / 100.0)

        # Add songs button
        add_frame = tk.Frame(self.root)
        add_frame.pack(pady=5)
        self.add_button = tk.Button(add_frame, text='Add Songs', command=self.add_songs)
        self.add_button.pack()

    # ------------------------------------------------------------------
    # Playlist and metadata handling
    # ------------------------------------------------------------------
    def add_songs(self) -> None:
        """Open a file dialog to select audio files and add them to the playlist."""
        file_types = [
            ("Audio Files", "*.mp3 *.wav *.ogg *.flac"),
            ("MP3 Files", "*.mp3"),
            ("WAV Files", "*.wav"),
            ("OGG Files", "*.ogg"),
            ("FLAC Files", "*.flac"),
            ("All Files", "*.*"),
        ]
        files = filedialog.askopenfilenames(title="Select audio files", filetypes=file_types)
        for file_path in files:
            # Avoid duplicates
            if file_path not in self.playlist:
                self.playlist.append(file_path)
                # Add a user friendly name in the listbox (just the file name)
                display_name = os.path.basename(file_path)
                self.playlist_listbox.insert(tk.END, display_name)
                # Extract metadata in a background thread to avoid blocking the UI
                threading.Thread(target=self._extract_and_store_metadata, args=(file_path,), daemon=True).start()

    def _extract_and_store_metadata(self, file_path: str) -> None:
        """Read metadata for a single file and store it in the metadata dictionary."""
        meta = extract_metadata(file_path)
        self.metadata[file_path] = meta

    def _on_select(self, event: tk.Event) -> None:
        """Handle selection changes in the playlist listbox."""
        # Determine which item is selected
        selection = self.playlist_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        # If the same track is clicked again, no need to reload
        if index == self.current_index:
            return
        self.current_index = index
        self._load_and_play(self.playlist[index])

    def _load_and_play(self, file_path: str, start_pos: float = 0.0) -> None:
        """Load the selected song into the player and start playback."""
        # Stop any current playback first
        self.player.stop()
        # Load the song; catching exceptions if the file is not a supported format
        try:
            self.player.load(file_path)
        except Exception as exc:
            # Show an error in the status line (or you could show a messagebox)
            self.title_var.set(f"Error loading {os.path.basename(file_path)}")
            self.artist_var.set(str(exc))
            self.album_var.set("")
            return
        # Retrieve metadata (may not be available immediately if still loading)
        meta = self.metadata.get(file_path)
        if not meta:
            # If metadata hasn't been extracted yet, display a placeholder
            self.title_var.set(os.path.splitext(os.path.basename(file_path))[0])
            self.artist_var.set("")
            self.album_var.set("")
            # Kick off extraction now
            threading.Thread(target=self._extract_and_store_metadata, args=(file_path,), daemon=True).start()
        else:
            self.title_var.set(meta.get('title', ''))
            self.artist_var.set(meta.get('artist', ''))
            album = meta.get('album', '')
            self.album_var.set(album)
        # Configure the progress bar maximum to the track length (if known)
        track_length = 0.0
        if meta and 'length' in meta:
            track_length = meta['length']
        self.progress_slider.config(to=track_length)
        # Enable the progress slider now that a track is loaded
        self.progress_slider.state(['!disabled'])
        # Initialise time label
        self.time_label.config(text=f"00:00 / {self._format_time(track_length)}")
        # Start playback
        self.player.play(start_pos)
        self.play_button.config(text='Pause')

    # ------------------------------------------------------------------
    # Playback control functions
    # ------------------------------------------------------------------
    def play_pause(self) -> None:
        """Handle play/pause button clicks."""
        # If nothing is currently playing and we have a playlist, start the first item
        if not self.player.playing:
            if self.current_index == -1 and self.playlist:
                self.current_index = 0
                self.playlist_listbox.selection_clear(0, tk.END)
                self.playlist_listbox.selection_set(self.current_index)
                self.playlist_listbox.activate(self.current_index)
                self._load_and_play(self.playlist[self.current_index])
            else:
                # If a song is loaded but not playing, resume from beginning
                self.player.play()
                self.play_button.config(text='Pause')
        else:
            # Toggle pause state
            self.player.pause()
            if self.player.paused:
                self.play_button.config(text='Play')
            else:
                self.play_button.config(text='Pause')

    def stop(self) -> None:
        """Stop playback and reset controls."""
        self.player.stop()
        self.play_button.config(text='Play')
        self.progress_var.set(0.0)
        self.time_label.config(text="00:00 / 00:00")
        # Disable the progress slider until a song is selected again
        self.progress_slider.state(['disabled'])

    def next_track(self) -> None:
        """Advance to the next track in the playlist."""
        if not self.playlist:
            return
        self.current_index = (self.current_index + 1) % len(self.playlist)
        self.playlist_listbox.selection_clear(0, tk.END)
        self.playlist_listbox.selection_set(self.current_index)
        self.playlist_listbox.activate(self.current_index)
        self._load_and_play(self.playlist[self.current_index])

    def prev_track(self) -> None:
        """Return to the previous track in the playlist."""
        if not self.playlist:
            return
        self.current_index = (self.current_index - 1) % len(self.playlist)
        self.playlist_listbox.selection_clear(0, tk.END)
        self.playlist_listbox.selection_set(self.current_index)
        self.playlist_listbox.activate(self.current_index)
        self._load_and_play(self.playlist[self.current_index])

    def change_volume(self, _event: str | None = None) -> None:
        """Adjust the player's volume based on the slider's position."""
        volume = self.volume_slider.get() / 100.0
        self.player.set_volume(volume)

    def _on_seek(self, _value: str) -> None:
        """Called when the progress slider is moved by the user (seeking)."""
        if not self.player.playing:
            return
        # Only seek when actively dragging (mouse button down); Tkinter calls this
        # function repeatedly even while updating from the timer, so only seek
        # if the left mouse button is currently pressed on the slider.
        if not self._slider_dragging:
            return
        try:
            new_pos = float(self.progress_var.get())
        except Exception:
            return
        # Avoid seeking unnecessarily if the difference is very small
        current_pos = self.player.get_position()
        if abs(new_pos - current_pos) > 0.5:  # threshold in seconds
            self.player.set_position(new_pos)

    # Bindings for slider drag start/end
    def _start_drag(self, _event: tk.Event) -> None:
        """Mark that the user has begun dragging the progress slider."""
        self._slider_dragging = True

    def _end_drag(self, _event: tk.Event) -> None:
        """Mark that the user has released the progress slider."""
        self._slider_dragging = False

    # ------------------------------------------------------------------
    # Update loop
    # ------------------------------------------------------------------
    def _update_loop(self) -> None:
        """Thread function that periodically updates the progress and time labels."""
        while True:
            # Sleep for half a second between updates
            time.sleep(0.5)
            if self.player.playing and not self.player.paused and self.current_index != -1:
                # Query current position and track length
                current_pos = self.player.get_position()
                file_path = self.playlist[self.current_index]
                meta = self.metadata.get(file_path)
                track_length = meta.get('length', 0.0) if meta else 0.0
                # Schedule UI updates on the main thread
                self.root.after(0, self._update_ui_state, current_pos, track_length)
                # If we have reached the end of the track (within a small margin), go to next track
                if track_length > 0 and current_pos >= track_length - 0.5:
                    # Ensure we don't call next multiple times due to multiple updates
                    self.root.after(0, self.next_track)

    def _update_ui_state(self, current_pos: float, track_length: float) -> None:
        """Update the progress bar and time label from the main thread."""
        # Update progress slider without triggering seek callback
        # Temporarily disable dragging flag to avoid self‑triggered seeks
        was_dragging = self._slider_dragging
        self._slider_dragging = False
        self.progress_var.set(current_pos)
        self._slider_dragging = was_dragging
        # Update time label
        time_text = f"{self._format_time(current_pos)} / {self._format_time(track_length)}"
        self.time_label.config(text=time_text)

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Return a minutes:seconds string for a floating point number of seconds."""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"