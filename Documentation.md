# 🎵 Python Lyrics Synchronization App - Documentation

## 1. Project Overview
The Python Lyrics Synchronization App is a desktop-based application designed to provide real-time synchronized lyrics display for songs. The app will allow users to:
- Detect and identify currently playing music (via microphone or system audio).
- Search and retrieve lyrics from online APIs.
- Display synchronized lyrics in a dedicated window with real-time highlighting.
- Support multiple languages for lyrics through translation APIs.

This project aims to create a seamless karaoke-like experience where lyrics are highlighted in sync with the music.

---

## 2. Features
1. **Music Detection**
   - Option 1: Capture sound using the device microphone.
   - Option 2: Detect songs playing on the same device via APIs like Spotify API, Apple Music API, or ShazamKit alternatives.

2. **Song Recognition**
   - Use APIs like **ACRCloud** or **Shazam API** to identify the song based on audio input.
   - Extract metadata: `title`, `artist`, `album`.

3. **Lyrics Retrieval**
   - Fetch lyrics using APIs:
     - [Musixmatch API](https://developer.musixmatch.com/)
     - [Genius API](https://docs.genius.com/)
   - Ensure retrieval of time-synced lyrics (LRC format if available).

4. **Lyrics Display**
   - A dedicated visualization panel/window inside the parent app.
   - Real-time highlighting of lyrics synchronized with playback.
   - Smooth scrolling option for karaoke-like view.

5. **Search Functionality**
   - Allow users to search songs manually if detection fails.
   - Display lyrics on-demand for any chosen track.

6. **Multi-Language Support**
   - Translate lyrics into multiple languages using APIs like **Google Translate API** or **DeepL API**.
   - Provide toggle option for preferred language.

7. **UI/UX Design**
   - Built with frameworks like **Tkinter**, **PyQt**, or **Kivy**.
   - Responsive window for lyrics display.
   - Highlighting with color transitions.

---

## 3. System Architecture

### 3.1 High-Level Workflow
1. **Input Layer**
   - Audio capture (mic/system).
   - Manual search query.

2. **Processing Layer**
   - Song recognition API → returns track metadata.
   - Lyrics API → fetch raw or time-synced lyrics.
   - Translation API (optional).

3. **Output Layer**
   - Lyrics visualization module (synchronized).
   - Highlighting and scrolling effect.

---

## 4. Technology Stack
- **Programming Language:** Python 3.x
- **UI Frameworks:** Tkinter / PyQt5 / Kivy
- **APIs:**
  - Song recognition: ACRCloud, Shazam API
  - Lyrics: Musixmatch, Genius
  - Translation: Google Translate, DeepL
- **Audio Processing:** pyaudio, sounddevice
- **Data Formats:** JSON, LRC

---

## 5. Modules

1. **audio_input.py**
   - Handles microphone/system audio capture.
   - Prepares audio snippet for recognition.

2. **song_recognition.py**
   - Connects with recognition APIs.
   - Extracts `title`, `artist`, `album`.

3. **lyrics_fetcher.py**
   - Connects to Musixmatch/Genius API.
   - Retrieves lyrics in LRC format if available.

4. **translation.py**
   - Interfaces with Google Translate/DeepL.
   - Translates fetched lyrics on demand.

5. **lyrics_display.py**
   - Manages lyrics rendering.
   - Syncs text with timestamps.
   - Highlights active line.

6. **main.py**
   - Parent window, orchestrates workflow.
   - Integrates modules together.

---

## 6. API Integration Plan

- **ACRCloud** (song recognition):
  - Endpoint: `/v1/identify`
  - Input: audio fingerprint
  - Output: track metadata

- **Musixmatch** (lyrics):
  - Endpoints:
    - `matcher.lyrics.get` → basic lyrics
    - `track.subtitle.get` → time-synced lyrics
  - Format: JSON

- **Google Translate API**:
  - Input: string lyrics
  - Output: translated text

---

## 7. Future Enhancements
- Karaoke mode with background video integration.
- Offline lyrics caching.
- Playlist support.
- Voice commands for lyrics search.
- Mobile version with Flutter or Kivy.

---

## 8. Challenges
- API limitations (rate limiting, paid subscriptions).
- Sync accuracy for lyrics without LRC files.
- Performance overhead for real-time translation.
- Cross-platform audio capture reliability.

---

## 9. Conclusion
This app bridges real-time music recognition and synchronized lyric visualization. With online API integration, it avoids database overhead while providing global, up-to-date lyrics access in multiple languages. The karaoke-like highlighting ensures an engaging and immersive music experience.

