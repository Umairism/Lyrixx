# 🎵 Lyrixx - Real-time Lyrics Synchronization App

Lyrixx is a Python desktop application that provides real-time synchronized lyrics display for songs. It detects currently playing music, identifies songs, and displays lyrics with karaoke-style highlighting.

## Features

- **Real-time Music Detection**: Capture audio via microphone or system audio
- **Song Recognition**: Identify songs using ACRCloud or Shazam APIs
- **Synchronized Lyrics**: Display lyrics with real-time highlighting
- **Multi-language Support**: Translate lyrics using Google Translate or DeepL
- **Manual Search**: Search for songs when automatic detection fails
- **Karaoke Mode**: Smooth scrolling with highlighted lyrics

## Installation

1. Clone the repository:
```bash
git clone https://github.com/umairism/lyrixx.git
cd lyrixx
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure API keys in `config/config.yaml`

5. Run the application:
```bash
python src/main.py
```

## Configuration

Copy `config/config.example.yaml` to `config/config.yaml` and add your API keys:

- ACRCloud API credentials
- Apiary API key for lyrics
- Google Translate API key (optional)

## Development

This project is structured as follows:

```
Lyrixx/
├── src/lyrixx/           # Main application modules
├── tests/                # Unit and integration tests
├── docs/                 # Documentation
├── config/               # Configuration files
├── assets/               # UI assets and resources
└── requirements.txt      # Python dependencies
```

## Contributing

Contributions are welcome! Please read the contributing guidelines and submit pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
