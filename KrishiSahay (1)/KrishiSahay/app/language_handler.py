"""
Language Handler for KrishiSahay.
Provides multilingual support for Indian farmers.
Uses googletrans for translation when available, with fallback to English.
"""
import re
from typing import Optional

# Supported Indian languages
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "bn": "Bengali",
    "or": "Odia",
    "ml": "Malayalam",
    "ur": "Urdu"
}

# Unicode ranges for Indian script detection
SCRIPT_RANGES = {
    "hi": (0x0900, 0x097F),  # Devanagari (Hindi, Marathi)
    "te": (0x0C00, 0x0C7F),  # Telugu
    "ta": (0x0B80, 0x0BFF),  # Tamil
    "kn": (0x0C80, 0x0CFF),  # Kannada
    "gu": (0x0A80, 0x0AFF),  # Gujarati
    "pa": (0x0A00, 0x0A7F),  # Gurmukhi (Punjabi)
    "bn": (0x0980, 0x09FF),  # Bengali
    "or": (0x0B00, 0x0B7F),  # Odia
    "ml": (0x0D00, 0x0D7F),  # Malayalam
    "ur": (0x0600, 0x06FF),  # Arabic (Urdu)
}

# Pre-built translation maps for common agricultural terms
TRANSLATION_MAP_EN_TO_HI = {
    "fertilizer": "उर्वरक",
    "pest": "कीट",
    "crop": "फसल",
    "water": "पानी",
    "soil": "मिट्टी",
    "seed": "बीज",
    "yield": "उपज",
    "harvest": "कटाई",
    "spray": "छिड़काव",
    "disease": "रोग",
    "irrigation": "सिंचाई",
    "government scheme": "सरकारी योजना",
}


class LanguageHandler:
    def __init__(self):
        self._translator = None
        self._init_translator()

    def _init_translator(self):
        """Try to initialize googletrans translator."""
        try:
            from googletrans import Translator
            self._translator = Translator()
            print("[LanguageHandler] googletrans loaded successfully.")
        except ImportError:
            print("[LanguageHandler] googletrans not available. Using passthrough mode.")
            self._translator = None

    def detect_language(self, text: str) -> str:
        """Detect language from script/character analysis."""
        # First try unicode-based detection (faster, offline)
        detected = self._detect_by_script(text)
        if detected != "en":
            return detected

        # Try googletrans if available
        if self._translator:
            try:
                result = self._translator.detect(text)
                lang = result.lang if hasattr(result, 'lang') else "en"
                return lang if lang in SUPPORTED_LANGUAGES else "en"
            except Exception:
                pass

        return "en"

    def _detect_by_script(self, text: str) -> str:
        """Detect Indian script by Unicode range analysis."""
        if not text:
            return "en"

        char_counts = {}
        for char in text:
            code_point = ord(char)
            for lang, (start, end) in SCRIPT_RANGES.items():
                if start <= code_point <= end:
                    char_counts[lang] = char_counts.get(lang, 0) + 1

        if not char_counts:
            return "en"

        # Return language with most characters
        best_lang = max(char_counts, key=char_counts.get)
        # Only return if at least 20% of characters match
        if char_counts[best_lang] / len(text) > 0.2:
            return best_lang
        return "en"

    def translate_to_english(self, text: str, source_lang: str) -> str:
        """Translate text to English for processing."""
        if source_lang == "en":
            return text

        if self._translator:
            try:
                result = self._translator.translate(text, src=source_lang, dest="en")
                return result.text if result and result.text else text
            except Exception as e:
                print(f"[LanguageHandler] Translation to EN failed: {e}")

        return text  # Return original if translation fails

    def translate_from_english(self, text: str, target_lang: str) -> str:
        """Translate English response to target language."""
        if target_lang == "en" or not target_lang:
            return text

        if self._translator:
            try:
                # Split into paragraphs to avoid token limits
                paragraphs = text.split("\n")
                translated_parts = []
                for para in paragraphs:
                    if para.strip():
                        result = self._translator.translate(para, src="en", dest=target_lang)
                        translated_parts.append(result.text if result and result.text else para)
                    else:
                        translated_parts.append(para)
                return "\n".join(translated_parts)
            except Exception as e:
                print(f"[LanguageHandler] Translation from EN failed: {e}")

        # Fallback: return English with language note
        if target_lang == "hi":
            return f"[हिंदी अनुवाद उपलब्ध नहीं - English में उत्तर]\n\n{text}"
        return text

    def get_supported_languages(self) -> dict:
        """Return supported language codes and names."""
        return SUPPORTED_LANGUAGES

    def get_language_name(self, code: str) -> str:
        """Get language name from code."""
        return SUPPORTED_LANGUAGES.get(code, "Unknown")
