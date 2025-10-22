# 🎵 Advanced GUI Music Player
*A modern desktop music player built in Python with Tkinter, Pygame, and Multithreading.*

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Cross--Platform-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-success)

---

## 🧠 Overview
**Advanced GUI Music Player** is a sleek and responsive desktop app designed for seamless audio playback.  
It lets you create playlists, control playback, and view real-time song metadata — all inside an elegant Tkinter interface.  
Powered by **Pygame** for sound processing and **Multithreading** for non-blocking performance, it delivers an experience that’s fast, smooth, and fun.

---

## ✨ Features

- 🎧 **Modern GUI** with a clean and intuitive layout.  
- 🔊 **Audio playback** for `.mp3`, `.wav`, `.ogg`, and `.flac` formats.  
- ⚙️ **Multithreaded engine** — UI stays responsive while music plays.  
- 🕒 **Progress bar & seek control** to jump within a track.  
- 🏷️ **Metadata display**: Title, Artist, Album, Duration.  
- 🗂️ **Dynamic playlist**: Add and remove songs easily.  
- 🎚️ Adjustable **volume control**.  
- 💻 Works on **Windows**, **macOS**, and **Linux**.

---

## 🧰 Tech Stack

| Component | Purpose |
|------------|----------|
| **Python 3.8+** | Core language |
| **Tkinter** | Graphical user interface |
| **Pygame** | Audio engine |
| **Mutagen** | Extracts metadata |
| **Threading** | Keeps GUI responsive |

---

## 🚀 Installation & Setup

### 1️⃣ Clone this repository
```bash
git clone https://github.com/<your-username>/advanced-gui-music-player.git
cd advanced-gui-music-player

 2️⃣ Create and activate a virtual environment
python3 -m venv venv
# macOS/Linux
source venv/bin/activate
# Windows
venv\Scripts\activate

3️⃣ Install dependencies
pip install -r requirements.txt

4️⃣ Run the app
python main.py

🧩 How to Use

Launch the app using python main.py.

Click “Add Songs” and select your music files (.mp3, .wav, .ogg, .flac).

Choose a track and hit Play.

Use:

▶️ Play / ⏸ Pause

⏹ Stop

⏮ Previous / ⏭ Next

🎚️ Volume slider

Watch song metadata update in real time and use the progress bar to seek.

🧑‍💻 Project Structure
music_player_project/
│
├── main.py              # Entry point
├── gui.py               # GUI built with Tkinter
├── player.py            # Handles audio playback
├── metadata.py          # Extracts song metadata
│
├── requirements.txt     # Dependencies
├── README.md            # Documentation
├── LICENSE              # MIT License
└── .gitignore

⚖️ License

Licensed under the MIT License
.
You are free to use, modify, and distribute this project with proper attribution.

🌱 Future Enhancements

💾 Save/load playlists

🌙 Dark mode

🎶 Equalizer visualization

📦 Convert into standalone .exe or .app builds