"""
EchoVerse Domain Extensions with Interactive Menu
------------------------------------------------
This module adds domain-focused adaptations for EchoVerse, enabling usage in:
- Healthcare (reading prescriptions, medical documents)
- Learning (textbooks, child-friendly narration)
- Government (official forms, local language helpdesk)

Now includes a simple interactive menu.

Dependencies:
- googletrans, gTTS, pygame
- Optional: pytesseract, pdf2image, Pillow (for OCR/PDF handling)

Disclaimer: The healthcare feature is for accessibility only, not a replacement for professional advice.
"""

import os
import io
from dataclasses import dataclass
from typing import Optional, Dict, Any

try:
    from googletrans import Translator
except ImportError:
    raise ImportError("googletrans is not installed. Run: pip install googletrans==4.0.0-rc1")

try:
    from gtts import gTTS
except ImportError:
    raise ImportError("gTTS is not installed. Run: pip install gTTS")

try:
    import pygame
except ImportError:
    raise ImportError("pygame is not installed. Run: pip install pygame")

try:
    import pytesseract
    from PIL import Image
    OCR_OK = True
except Exception:
    OCR_OK = False
    print("[Warning] OCR libraries (pytesseract, Pillow) not available. Image-to-text features will be disabled.")

try:
    from pdf2image import convert_from_path
    PDF_OK = True
except Exception:
    PDF_OK = False
    print("[Warning] pdf2image not available. PDF-to-text features will be disabled.")

# Safe initialization for audio (with fallback)
AUDIO_AVAILABLE = True
try:
    pygame.mixer.init()
except Exception as e:
    AUDIO_AVAILABLE = False
    print(f"[Warning] Audio playback not available ({e}). Falling back to save-only mode.")

@dataclass
class DomainProfile:
    name: str
    default_lang: str = "en"
    tone: Optional[str] = None
    options: Dict[str, Any] = None


def speak_text(text: str, lang: str = "en", slow: bool = False, play_audio: bool = True, save_only: bool = False):
    if not text.strip():
        print("[Info] No text provided for speech.")
        return None

    try:
        speech = gTTS(text=text, lang=lang, slow=slow)
    except Exception as e:
        print(f"[Error] TTS generation failed: {e}")
        return None

    buf = io.BytesIO()
    speech.write_to_fp(buf)
    buf.seek(0)

    temp_file = "__echoverse_temp.mp3"
    try:
        with open(temp_file, "wb") as f:
            f.write(buf.read())
        print(f"[Info] Speech saved to {temp_file}")
    except Exception as e:
        print(f"[Error] Failed to save speech file: {e}")
        return None

    if save_only or not AUDIO_AVAILABLE:
        if not AUDIO_AVAILABLE:
            print("[Info] Audio not available. Speech saved to file only.")
        return temp_file

    if play_audio:
        try:
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            print("[Info] Playing audio...")
        except Exception as e:
            print(f"[Error] Failed to play audio: {e}")
    return temp_file


def translate_content(text: str, target: str = "en") -> str:
    try:
        translator = Translator()
        translated = translator.translate(text, dest=target)
        print(f"[Info] Translation complete: {translated.text[:50]}...")
        return translated.text
    except Exception as e:
        print(f"[Warning] Translation failed: {e}")
        return text


def simple_summary(text: str) -> str:
    parts = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    summary = ". ".join(parts[:3]) + ("." if parts else "")
    print(f"[Info] Summary generated: {summary[:50]}...")
    return summary


class DomainManager:
    def __init__(self):
        self.domains = {
            "healthcare": DomainProfile(name="healthcare", default_lang="en", tone="clear"),
            "learning": DomainProfile(name="learning", default_lang="en", tone="engaging"),
            "smartgov": DomainProfile(name="smartgov", default_lang="en", tone="neutral"),
        }

    def run_pipeline(self, domain: str, input_data: str, lang: Optional[str] = None, **kwargs):
        print(f"[Info] Running pipeline for domain: {domain}")
        profile = self.domains.get(domain.lower())
        if not profile:
            raise ValueError(f"Unsupported domain: {domain}")

        lang = lang or profile.default_lang

        text = input_data
        if os.path.exists(input_data):
            print(f"[Info] Extracting text from file: {input_data}")
            text = self._extract_text(input_data)

        if domain.lower() == "healthcare":
            result = self._healthcare(text, lang=lang, **kwargs)
        elif domain.lower() == "learning":
            result = self._learning(text, lang=lang, **kwargs)
        elif domain.lower() == "smartgov":
            result = self._smartgov(text, lang=lang, **kwargs)
        else:
            output = translate_content(text, target=lang)
            result = simple_summary(output)
            if kwargs.get("speak", True):
                speak_text(result, lang=lang, play_audio=kwargs.get("play_audio", True), save_only=kwargs.get("save_only", False))

        print(f"[Output] Final processed text: {result}")
        return result

    def _extract_text(self, path: str) -> str:
        ext = os.path.splitext(path)[1].lower()
        if ext in [".txt", ".md"]:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                    print("[Info] Text file content loaded.")
                    return content
            except Exception as e:
                print(f"[Error] Failed to read text file: {e}")
                return ""

        if ext in [".png", ".jpg", ".jpeg", ".bmp"]:
            if OCR_OK:
                try:
                    content = pytesseract.image_to_string(Image.open(path))
                    print("[Info] OCR text extracted from image.")
                    return content
                except Exception as e:
                    print(f"[Error] OCR failed: {e}")
            else:
                print("[Warning] OCR not available. Cannot extract text from images.")

        if ext == ".pdf":
            if PDF_OK and OCR_OK:
                try:
                    pages = convert_from_path(path)
                    content = "\n".join(pytesseract.image_to_string(p) for p in pages)
                    print("[Info] Text extracted from PDF.")
                    return content
                except Exception as e:
                    print(f"[Error] Failed to extract text from PDF: {e}")
            else:
                print("[Warning] PDF support not available. Install pdf2image and pytesseract.")

        print("[Info] No text extracted.")
        return ""

    def _healthcare(self, text: str, lang: str, speak: bool = True, **kwargs):
        print("[Demo] Healthcare input received.")
        output = translate_content(text, target=lang)
        simplified = simple_summary(output)
        if speak:
            speak_text(simplified, lang=lang, play_audio=kwargs.get("play_audio", True), save_only=kwargs.get("save_only", False))
        print(f"[Demo] Healthcare pipeline finished. Output: {simplified}")
        return simplified

    def _learning(self, text: str, lang: str, speak: bool = True, **kwargs):
        print("[Demo] Learning input received.")
        output = translate_content(text, target=lang)
        engaging = output.replace(".", "!", 1) if kwargs.get("child_mode") else output
        if speak:
            speak_text(engaging, lang=lang, play_audio=kwargs.get("play_audio", True), save_only=kwargs.get("save_only", False))
        print(f"[Demo] Learning pipeline finished. Output: {engaging}")
        return engaging

    def _smartgov(self, text: str, lang: str, speak: bool = True, **kwargs):
        print("[Demo] SmartGov input received.")
        output = translate_content(text, target=lang)
        short = simple_summary(output)
        if speak:
            speak_text(short, lang=lang, play_audio=kwargs.get("play_audio", True), save_only=kwargs.get("save_only", False))
        print(f"[Demo] SmartGov pipeline finished. Output: {short}")
        return short


# ---------------- INTERACTIVE MENU ----------------
if __name__ == "__main__":
    manager = DomainManager()

    print("\n===== EchoVerse Domain Menu =====")
    print("1. Healthcare Chatbot")
    print("2. Learning Assistant")
    print("3. SmartGov Helpdesk")
    choice = input("\nSelect an option (1-3): ").strip()

    if choice == "1":
        text = input("Enter healthcare text (e.g., prescription): ")
        manager.run_pipeline("healthcare", text)
    elif choice == "2":
        text = input("Enter learning text (e.g., a textbook line): ")
        child_mode = input("Child mode? (y/n): ").strip().lower() == "y"
        manager.run_pipeline("learning", text, child_mode=child_mode)
    elif choice == "3":
        text = input("Enter government-related text: ")
        manager.run_pipeline("smartgov", text)
    else:
        print("Invalid option.")