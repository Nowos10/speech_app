from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS
from gtts.lang import tts_langs
from pathlib import Path
from datetime import datetime

# Available languages
# Format: Number: (Language Name, gTTS Code)

LANGUAGES = {
    "1": ("English", "en"),
    "2": ("French", "fr"),
    "3": ("Spanish", "es"),
    "4": ("German", "de"),
    "5": ("Italian", "it"),
    "6": ("Portuguese", "pt"),
    "7": ("Hindi", "hi"),
    "8": ("Arabic", "ar"),
    "9": ("Japanese", "ja"),
    "10": ("Korean", "ko")
}

# Create a directory for generated audio files
OUTPUT_DIR = Path("audio")
OUTPUT_DIR.mkdir(exist_ok=True)


def display_languages():
    """Display all available languages."""

    for number, (name, code) in LANGUAGES.items():
        print(f"{number}. {name}")


def select_language(language_type):
    """Allow users to select a language."""

    while True:
        print(f"\n===== SELECT {language_type.upper()} LANGUAGE =====")

        display_languages()

        choice = input(
            f"\nSelect {language_type.lower()} language (1-10): "
        ).strip()

        if choice in LANGUAGES:
            return LANGUAGES[choice]

        print("\nInvalid selection. Please try again.")


# Error messages some services return as if they were translated text
SERVICE_ERROR_MESSAGES = [
    "INVALID SOURCE LANGUAGE",
    "INVALID TARGET LANGUAGE",
    "INVALID LANGPAIR",
    "QUERY LENGTH LIMIT EXCEEDED"
]


def is_valid_translation(translated):
    """Return True if the text is a real, non-empty translation."""

    if not translated or not translated.strip():
        return False

    return not any(
        error in translated.upper()
        for error in SERVICE_ERROR_MESSAGES
    )


def translate_with_google(text, source, target):
    """Translate using Google Translate."""

    return GoogleTranslator(source=source, target=target).translate(text)


def translate_with_mymemory(text, source, target):
    """Translate using MyMemory."""

    translator = MyMemoryTranslator(source=source, target=target)

    translated = translator.translate(text)

    # MyMemory sometimes ranks a blank translation first.
    # If that happens, use the first valid translation from its other results.
    if not is_valid_translation(translated):
        matches = translator.translate(text, return_all=True) or []
        for match in matches:
            candidate = (
                match.get("translation", "")
                if isinstance(match, dict) else match
            )
            if is_valid_translation(candidate):
                return candidate

    return translated


# Services to try, in order of preference
TRANSLATION_SERVICES = [
    ("Google Translate", translate_with_google),
    ("MyMemory", translate_with_mymemory)
]


def translate_text(text, source_language, target_language):
    """
    Translate text between selected languages.

    Tries each service in TRANSLATION_SERVICES in turn and
    returns (translated_text, service_name) from the first that works.
    """

    source = source_language.lower()
    target = target_language.lower()
    failures = []

    for service_name, translate in TRANSLATION_SERVICES:
        try:
            translated = translate(text, source, target)
        except Exception as error:
            failures.append(f"{service_name}: {type(error).__name__}")
            print(f"{service_name} unavailable, trying next service...")
            continue

        if is_valid_translation(translated):
            return translated, service_name

        failures.append(f"{service_name}: empty or invalid response")
        print(f"{service_name} returned no translation, trying next service...")

    raise ValueError(
        "All translation services failed ("
        + "; ".join(failures)
        + "). Please try again later."
    )


def generate_speech(text, language_code):
    """Generate an MP3 file containing translated speech."""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    filename = (
        OUTPUT_DIR /
        f"translation_{language_code}_{timestamp}.mp3"
    )

    speech = gTTS(
        text=text,
        lang=language_code,
        slow=False
    )

    speech.save(str(filename))

    return filename


def main():

    print("\n===================================")
    print("   MULTILINGUAL SPEECH TRANSLATOR")
    print("===================================")

    # Step 1: Select source language
    source_name, source_code = select_language("Source")

    # Step 2: Select target language
    target_name, target_code = select_language("Target")

    # Step 3: Prevent identical source and target languages
    if source_code == target_code:
        print(
            "\nSource and target languages cannot be the same."
        )
        return

    # Step 4: Collect text
    text = input(
        f"\nEnter text in {source_name}: "
    ).strip()

    if not text:
        print("\nError: Please enter some text.")
        return

    # Step 5: Check that gTTS supports the target language
    if target_code not in tts_langs():
        print(
            f"\nSpeech generation is unavailable for {target_name}."
        )
        return

    print(
        f"\nTranslating from {source_name} to {target_name}..."
    )

    try:
        # Step 6: Translate
        translated_text, service_name = translate_text(
            text,
            source_name,
            target_name
        )

        print("\n===================================")
        print("         TRANSLATION RESULT")
        print("===================================")

        print(f"\nOriginal Text ({source_name}):")
        print(text)

        print(f"\nTranslated Text ({target_name}):")
        print(translated_text)

        print(f"\nTranslated by: {service_name}")

        # Step 7: Convert translated text to speech
        audio_file = generate_speech(
            translated_text,
            target_code
        )

        print("\n===================================")
        print("       TRANSLATION SUCCESSFUL")
        print("===================================")

        print(f"\nAudio saved to: {audio_file.resolve()}")

    except Exception as error:
        print(f"\nTranslation failed: {error}")


if __name__ == "__main__":
    main()