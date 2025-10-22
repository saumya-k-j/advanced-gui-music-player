"""
player.py
-----------

This module defines the `AudioPlayer` class which wraps Pygame's mixer to provide
simple methods for loading, playing, pausing, stopping and seeking within an
audio file.  It also tracks the play state (playing/paused) and exposes
convenience methods for adjusting volume and querying the current position.

Because the Pygame mixer is a singleton per process, only one AudioPlayer
instance should be created at a time.  Attempting to play multiple songs
concurrently will result in one stopping the other.
"""

from __future__ import annotations

import threading
from typing import Optional

import pygame


class AudioPlayer:
    """A simple wrapper around Pygame's music module for audio playback."""

    def __init__(self) -> None:
        """Initialise the mixer and prepare internal state."""
        # Initialize the Pygame mixer only once.  Calling `pygame.mixer.init()`
        # multiple times can raise an exception, so we guard against it.  The
        # mixer init may fail if no audio device is available.
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        # We'll use the music module for streaming playback.  Only one stream
        # can be played at a time via mixer.music.
        self.current_song: Optional[str] = None
        self.playing: bool = False
        self.paused: bool = False
        # Lock to synchronise access from multiple threads.
        self._lock = threading.Lock()

    def load(self, file_path: str) -> None:
        """Load an audio file from the given path.

        This must be called before `play()` for a new track.  If the file
        cannot be loaded, Pygame will raise an exception which should be
        caught by the caller.
        """
        with self._lock:
            pygame.mixer.music.load(file_path)
            self.current_song = file_path
            self.playing = False
            self.paused = False

    def play(self, start_pos: float = 0.0) -> None:
        """Start playback of the loaded song from a given position in seconds.

        If a song is already playing or paused, this will restart it from the
        specified position.  The `start_pos` parameter is only honoured for
        certain file types (e.g., OGG and some MP3 files).  Unsupported
        formats will simply start from the beginning.
        """
        with self._lock:
            # loops=0 plays the music once; negative loops values repeat
            pygame.mixer.music.play(loops=0, start=start_pos)
            self.playing = True
            self.paused = False

    def pause(self) -> None:
        """Toggle between pause and unpause.

        If music is currently playing, it will be paused.  If it is paused,
        playback will resume from the point where it was paused.  If nothing
        is playing, this has no effect.
        """
        with self._lock:
            if self.playing and not self.paused:
                pygame.mixer.music.pause()
                self.paused = True
            elif self.playing and self.paused:
                pygame.mixer.music.unpause()
                self.paused = False

    def stop(self) -> None:
        """Stop playback and reset internal state."""
        with self._lock:
            pygame.mixer.music.stop()
            self.playing = False
            self.paused = False

    def set_volume(self, volume: float) -> None:
        """Set the playback volume (0.0 silent, 1.0 maximum)."""
        # Clamp the volume to the [0,1] range for safety.
        volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(volume)

    def get_position(self) -> float:
        """Return the playback position in seconds.

        Pygame's `get_pos()` returns the number of milliseconds since
        `play()` was called.  If the music is paused, this value stops
        increasing.  When nothing is playing it returns -1.
        """
        # Convert from milliseconds to seconds.
        pos_ms = pygame.mixer.music.get_pos()
        return pos_ms / 1000.0 if pos_ms >= 0 else 0.0

    def set_position(self, pos: float) -> None:
        """Seek to a new position within the current song.

        Because Pygame's music module does not provide a dedicated seek
        operation, we achieve seeking by restarting playback from the new
        position.  This preserves the play/pause state.  Note that the
        `start` parameter is not supported for all formats, so this may
        silently start from the beginning on some files.
        """
        with self._lock:
            if self.current_song is None:
                return
            # We re‐load the current song to ensure the new start position is used.
            pygame.mixer.music.load(self.current_song)
            # Keep the previous volume
            volume = pygame.mixer.music.get_volume()
            # Determine whether we were paused or playing
            was_paused = self.paused
            # Start playing from the new position
            pygame.mixer.music.play(loops=0, start=pos)
            pygame.mixer.music.set_volume(volume)
            self.playing = True
            self.paused = False
            # If the music was previously paused, immediately pause again
            if was_paused:
                pygame.mixer.music.pause()
                self.paused = True

    def is_busy(self) -> bool:
        """Return True if music is currently playing or paused."""
        return pygame.mixer.music.get_busy()