# Multilingual Speech Translator

A command-line Python app that translates text between 10 languages and reads the translation aloud as an MP3 file.

## Features

- Translates between English, French, Spanish, German, Italian, Portuguese, Hindi, Arabic, Japanese and Korean
- Uses Google Translate first and falls back to MyMemory automatically if Google is unavailable
- Converts the translated text to speech with Google Text-to-Speech (gTTS)
- Saves each result as a time-stamped MP3 in the `audio/` folder

## Requirements

- Python 3.8 or newer
- An internet connection (translation and speech are both online services)

## Installation

Clone the repository and set up a virtual environment:

```bash
git clone https://github.com/Nowos10/speech_app.git
cd speech_app
python3 -m venv .venv
```

Activate the virtual environment:

```bash
# Linux / macOS / WSL
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

The app will ask you to:

1. Pick a source language (1-10)
2. Pick a target language (1-10)
3. Type the text to translate

Example session:

```
Select source language (1-10): 1
Select target language (1-10): 2

Enter text in English: Hello how are you

Translating from English to French...

Translated Text (French):
Bonjour comment allez vous

Translated by: MyMemory

Audio saved to: /path/to/speech_app/audio/translation_fr_20261116_214251_036046.mp3
```

## How translation works

The app tries each service in order and uses the first one that returns a valid translation:

1. **Google Translate**: usually the best quality, but Google may temporarily block automated requests from your network.
2. **MyMemory**: a free service that is used when Google fails. If its top result is blank, the app picks the next valid result.

To change the order or add another service, edit the `TRANSLATION_SERVICES` list in `main.py`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'deep_translator'` | Dependencies aren't installed in the Python you're running | Activate the virtual environment and run `pip install -r requirements.txt` |
| `Google Translate unavailable, trying next service...` | Google is rate-limiting your network | Nothing to do: MyMemory takes over. Google usually works again after a few hours |
| `All translation services failed` | Both services are down, or MyMemory's daily limit (about 5,000 characters) is used up | Try again later |
| `Speech generation is unavailable for ...` | gTTS doesn't support that language | Choose a different target language |

## Project structure

```
speech_app/
├── main.py            # The application
├── requirements.txt   # Python dependencies
├── README.md
└── audio/             # Generated MP3 files (created automatically, not tracked by git)
```

## Built with

- [deep-translator](https://github.com/nidhaloff/deep-translator): translation services
- [gTTS](https://github.com/pndurette/gTTS): text-to-speech
