# Advanced GUI Music Player

This repository contains a cross‑platform desktop music player written in Python.  It provides a graphical user interface built with Tkinter for managing playlists and controlling audio playback.  Sound is handled through Pygame, and metadata is extracted from your audio files using the `mutagen` library.  To ensure the user interface remains responsive while music is playing or files are loading, the program uses threads to perform background work.

## Features

* **Interactive GUI** – a native desktop application built with Tkinter.  Buttons and sliders allow you to play, pause, stop, skip to the next or previous song, and adjust the volume.
* **Playlist management** – add one or more songs to a playlist using a file dialog, and select tracks from a scrollable list.
* **Metadata display** – automatically reads and shows the song title, artist, album and track length.  This information is extracted using the `mutagen` library and is updated whenever a new track is selected.
* **Real‑time progress bar** – a slider displays the current playback position and updates in real time.  You can drag the slider to seek to a different part of the song (when supported by the audio format).
* **Volume control** – adjust the output volume with a horizontal slider.
* **Responsive with multithreading** – audio playback and long running tasks such as metadata extraction run in background threads to keep the interface smooth and responsive.

## Installation

### 1. Clone the repository

Clone this repository to your local machine.  If you intend to push it to GitHub later, you can initialise your own remote repository and push to it.

```bash
git clone <your git repository URL>
cd music_player_project
```

### 2. (Optional) Create a virtual environment

It is best practice to isolate project dependencies.  You can do this using Python's built‑in `venv` module:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
```

### 3. Install dependencies

Install the required third‑party packages listed in `requirements.txt` using pip:

```bash
pip install -r requirements.txt
```

The dependencies are:

* **pygame** – provides audio playback facilities.
* **mutagen** – reads audio metadata such as title, artist, album and length.

Tkinter is included with most Python distributions.  On some Linux distributions you may need to install it separately (e.g., `sudo apt install python3‑tk`).

## Usage

Run the application by executing the `main.py` script:

```bash
python main.py
```

This will open the music player window.  Use the **Add Songs** button to select one or more audio files (MP3, WAV, OGG or FLAC).  The selected files will appear in the playlist listbox.  Click on a song in the list and press **Play** to start listening.  The **Play/Pause** button toggles between playing and pausing.  You can stop playback, go to the next or previous track, and adjust the volume.  A slider below the playlist shows the current position in the track; you can drag it to seek to another time (depending on format support).

## Notes and Limitations

* **Supported file formats** – the player relies on Pygame for audio decoding.  Pygame supports common formats such as MP3, OGG, WAV and FLAC.  If you encounter a file that does not play, consider converting it to a supported format.
* **Seeking** – moving the progress bar will attempt to restart the track from the selected position using `pygame.mixer.music.play(start=position)`.  This parameter is only supported for certain file types; if seeking does not work for a particular file, the slider will continue to reflect the position but dragging it will have no effect.
* **Cross‑platform** – the application should run on Windows, macOS and Linux provided Python, Tkinter, Pygame and Mutagen are installed.  On Linux, you might need to install additional packages to enable MP3 support in SDL (which Pygame uses).
* **Educational code** – this project was built as a learning exercise in GUI development, audio processing, and multithreaded programming in Python.  Feel free to extend it with your own features such as playlists saved to disk, shuffle/repeat modes, or integration with online streaming services.

## Contributing

If you wish to improve this project, feel free to fork it and submit a pull request.  Please test your changes on your platform before submitting.  Suggestions for enhancements and bug reports are welcome.

## License

This project is released under the MIT License.  See `LICENSE` for details.