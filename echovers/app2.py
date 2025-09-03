import speech_recognition as sr
from gtts import gTTS
from googletrans import Translator
import pygame

# 🎤 Step 1: Capture voice input and convert to text
def capture_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as mic:
        print("\n🎙️ Speak now (say 'exit' to quit)...")
        recognizer.adjust_for_ambient_noise(mic)   # Reduce background noise
        audio = recognizer.listen(mic)

    try:
        text = recognizer.recognize_google(audio, language="en-IN")  # English (India)
        print("✅ Recognized Speech:", text)
        return text
    except sr.UnknownValueError:
        print("⚠️ Could not understand audio.")
        return ""
    except sr.RequestError:
        print("❌ Network error: Speech service unavailable.")
        return ""

# 🌍 Step 2: Translate text into another language
def convert_language(text, lang_code="hi"):
    translator = Translator()
    translated = translator.translate(text, dest=lang_code)
    print(f"🌐 Translation [{lang_code}]: {translated.text}")
    return translated.text

# 🔊 Step 3: Convert text to speech and play
def generate_audio(text, lang_code="hi"):
    tts = gTTS(text=text, lang=lang_code, slow=False)
    file = "narration.mp3"
    tts.save(file)

    pygame.mixer.init()
    pygame.mixer.music.load(file)
    pygame.mixer.music.play()

    # Wait until playback finishes
    while pygame.mixer.music.get_busy():
        continue

# 🚀 Step 4: Main program loop
if __name__ == "__main__":
    while True:
        # Listen to microphone
        speech_text = capture_voice()

        if speech_text.lower() == "exit":
            print("👋 Exiting system.")
            break

        if speech_text:
            # Choose target language
            print("\n🌍 Language Options: en=English | hi=Hindi | te=Telugu | fr=French | es=Spanish | de=German | ja=Japanese")
            target_lang = input("Enter language code: ").strip()

            # Translate and narrate
            translated_text = convert_language(speech_text, lang_code=target_lang)
            generate_audio(translated_text, lang_code=target_lang)
