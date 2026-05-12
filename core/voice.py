import os
import subprocess
import shutil
import threading
import time
import warnings
import sys
from typing import Optional, Union, List
from utils.logger import get_logger
from config.settings import Settings

logger = get_logger(__name__)
settings = Settings()

# Suppress macOS audio hardware warnings
os.environ['JACK_NO_AUDIO_RESERVATION'] = '1'
os.environ['AUDIO_DRIVER_IGNORE_WARNINGS'] = '1'

# Suppress Python/scipy warnings
warnings.filterwarnings('ignore')
if hasattr(sys, 'dont_write_bytecode'):
    sys.dont_write_bytecode = True

from contextlib import contextmanager, redirect_stderr

@contextmanager
def ignore_stderr():
    """Context manager to suppress C-level stderr (PortAudio warnings)"""
    devnull = os.open(os.devnull, os.O_WRONLY)
    old_stderr = os.dup(2)
    sys.stderr.flush()
    os.dup2(devnull, 2)
    os.close(devnull)
    try:
        yield
    finally:
        os.dup2(old_stderr, 2)
        os.close(old_stderr)

# Optional import of SpeechRecognition
try:
    import speech_recognition as sr
except Exception:
    sr = None


class VoiceInterface:
    """Voice input/output with graceful fallbacks.

    Behavior:
    - Prefer SpeechRecognition + microphone for input when available.
    - Fall back to console text input if microphone or SR unavailable.
    - Use macOS `say` for TTS when available, otherwise print to console.
    - All timing and device options are configurable via `config.settings`.
    """

    def __init__(self):
        self.recognizer = None
        self.microphone_index = None
        self.microphone_available = False

        # Tuner values from settings
        try:
            self.listen_timeout = int(settings.RECOGNIZER_LISTEN_TIMEOUT)
            self.phrase_time_limit = int(settings.RECOGNIZER_PHRASE_TIME_LIMIT)
            self.calibrate_duration = float(settings.MICROPHONE_CALIBRATE_DURATION)
            self.dynamic_energy = bool(settings.RECOGNIZER_DYNAMIC_ENERGY)
        except Exception:
            # Fallback defaults — tuned for accuracy and speed
            self.listen_timeout = 6
            self.phrase_time_limit = 10
            self.calibrate_duration = 0.5  # Reduced from 1.0 for speed
            self.dynamic_energy = True

        # If TEXT_ONLY_MODE is enabled, skip microphone initialization
        if getattr(settings, 'TEXT_ONLY_MODE', False):
            logger.info("TEXT_ONLY_MODE enabled - skipping microphone initialization")
            self.recognizer = None
            self.microphone = None
            self.microphone_available = False
            # Continue to TTS initialization below instead of returning

        # Initialize microphone/speech recognition only if not in TEXT_ONLY_MODE
        elif sr:
            # Resolve microphone index if set
            if getattr(settings, 'MICROPHONE_INDEX', ''):
                try:
                    self.microphone_index = int(settings.MICROPHONE_INDEX)
                except Exception:
                    self.microphone_index = None
            
            try:
                self.recognizer = sr.Recognizer()
                # ===== ENHANCED TUNING FOR MAXIMUM ACCURACY =====
                # Pause threshold: How long to wait for silence to indicate end of command
                self.recognizer.pause_threshold = 0.5    # ULTRA-FAST RESPONSIVE (was 0.8)
                # Non-speaking duration: Milliseconds of silence between speech segments
                self.recognizer.non_speaking_duration = 0.3  # Responsive (was 0.6)
                # Phrase threshold: How much sound needed to register as speech start
                self.recognizer.phrase_threshold = 0.15    # Balanced (was 0.3)
                # Dynamic energy ratio: Noise rejection strength
                self.recognizer.dynamic_energy_ratio = 1.2  # Moderate noise rejection (was 1.5)
                
                if not self.dynamic_energy:
                    self.recognizer.energy_threshold = 250  # Balanced (was 400)
                    self.recognizer.dynamic_energy_threshold = False
                else:
                    self.recognizer.dynamic_energy_threshold = True
                    self.recognizer.energy_threshold = 250  # Balanced starting point (was 400)

                # Try to instantiate Microphone with stderr suppression and multi-rate retry
                with ignore_stderr():
                    rates = [48000, 44100, 16000]
                    success = False
                    last_error = ""

                    for rate in rates:
                        try:
                            logger.debug(f"Attempting microphone initialization at {rate}Hz...")
                            if self.microphone_index is not None:
                                self.microphone = sr.Microphone(
                                    device_index=self.microphone_index,
                                    sample_rate=rate,
                                    chunk_size=1024
                                )
                            else:
                                self.microphone = sr.Microphone(
                                    sample_rate=rate,
                                    chunk_size=1024
                                )
                            
                            # Test the stream immediately to catch lazy initialization errors
                            with self.microphone as source:
                                pass
                            
                            self.microphone_available = True
                            logger.info(f"✓ Microphone initialized successfully at {rate}Hz")
                            success = True
                            break
                        except Exception as e:
                            last_error = str(e)
                            logger.debug(f"Microphone failed at {rate}Hz: {last_error}")
                            continue

                    if not success:
                        logger.warning(f"Microphone initialization failed. This often happens if another app (like Siri or FaceTime) is using the mic. I will keep trying in the background. Last error: {last_error}")
                        self.microphone = None
                        # We keep it as False for now, but we'll allow retry later
                        self.microphone_available = False

                logger.info("✓ SpeechRecognition system ready")
            except Exception as e:
                logger.warning(f"SpeechRecognition initialization failed: {e}")
                self.recognizer = None
                self.microphone = None
                self.microphone_available = False
        else:
            logger.info("→ speech_recognition package not available; using text input fallback")

        # TTS availability: prefer macOS 'say' (shipped on macOS)
        self.has_say = shutil.which('say') is not None

    def speak(self, text: str, async_mode: bool = False, voice: Optional[str] = None):
        """Speak text with professional voice settings. If async_mode True, speak in background thread.
        
        Real-time voice output for immediate assistant response.
        Supports language-specific voices: 'piya' (Bengali), 'lekha' (Hindi).
        """
        if not text:
            return

        def _speak_sync(t: str, v: Optional[str]):
            # sanitize text for speech
            clean_text = t.replace('"', '').replace("'", "")
            logger.info(f"Speaking: {clean_text[:50]}...")

            # Use macOS 'say' if available (provides real-time voice output)
            if self.has_say:
                try:
                    # Select voice
                    if v:
                        voice_name = v
                    else:
                        # Default logic: check if text contains Bengali or Hindi characters
                        if any('\u0980' <= char <= '\u09FF' for char in t): # Bengali range
                            voice_name = 'Piya'
                        elif any('\u0900' <= char <= '\u097F' for char in t): # Devanagari (Hindi) range
                            voice_name = 'Lekha'
                        else:
                            voice_name = getattr(settings, 'VOICE_NAME', 'Daniel')
                    
                    rate = str(getattr(settings, 'VOICE_RATE', 180))
                    
                    # -v voice, -r rate
                    subprocess.run(
                        ['say', '-v', voice_name, '-r', rate, clean_text], 
                        check=False,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    logger.debug(f"✓ Spoke text in real-time using voice: {voice_name} at rate: {rate}")
                    return
                except Exception as e:
                    logger.warning(f"macOS 'say' failed: {e}")

            # Fallback: print to console (text mode)
            print(f"\n[JARVIS VOICE]: {clean_text}\n")

        if async_mode:
            # Background thread for non-blocking speech
            thread = threading.Thread(target=_speak_sync, args=(text, voice), daemon=True)
            thread.start()
        else:
            # Synchronous speech (blocking, ensures response completes)
            _speak_sync(text, voice)

    def listen(self, wake_word: Optional[Union[str, List[str]]] = None, language: str = "en-US") -> Optional[str]:
        """Listen for speech and return the user's command (without wake word if provided).

        Returns None when nothing recognized or wake word not detected.
        """
        # Accept a single wake word or a list of phrases.
        if wake_word is None:
            wake_phrases: List[str] = []
        elif isinstance(wake_word, (list, tuple)):
            wake_phrases = [str(w).strip().lower() for w in wake_word if str(w).strip()]
        else:
            wake_phrases = [str(wake_word).strip().lower()] if str(wake_word).strip() else []

        # If no wake phrases were provided, use default WAKE_WORD for microphone mode.
        if not wake_phrases and not settings.TEXT_ONLY_MODE:
            default_wake = getattr(settings, 'WAKE_WORD', 'jarvis')
            if default_wake:
                wake_phrases = [default_wake.strip().lower()]

        if settings.TEXT_ONLY_MODE or not self.microphone_available:
            if settings.TEXT_ONLY_MODE:
                logger.debug("TEXT_ONLY_MODE enabled - using text input only")
                primary_wake = wake_phrases[0] if wake_phrases else getattr(settings, 'WAKE_WORD', 'jarvis')
                return self._text_input_fallback(primary_wake)
            else:
                logger.warning("No microphone available - auto-enabling TEXT_ONLY_MODE to prevent terminal loop")
                settings.TEXT_ONLY_MODE = True
                primary_wake = wake_phrases[0] if wake_phrases else getattr(settings, 'WAKE_WORD', 'jarvis')
                return self._text_input_fallback(primary_wake)

        # SELF-HEALING: If mic was previously unavailable, try to re-init it now
        if not self.microphone_available:
            try:
                import speech_recognition as sr
                # quick check if we can open a dummy microphone
                test_mic = sr.Microphone()
                with test_mic as source:
                    pass
                self.microphone = test_mic
                self.microphone_available = True
                logger.info("✓ Microphone self-healed and is now available!")
            except Exception:
                # Still busy, continue to fallback
                pass

        try:
            return self._listen_with_microphone(wake_phrases, language=language)
        except Exception as e:
            logger.warning(f"Microphone error: {e}")
            # Do NOT permanently disable. Just mark as unavailable for THIS attempt.
            # self.microphone_available = False # Removed to allow self-healing retry
            
            # Temporary fallback for this one command
            if settings.TEXT_ONLY_MODE:
                primary_wake = wake_phrases[0] if wake_phrases else getattr(settings, 'WAKE_WORD', 'jarvis')
                return self._text_input_fallback(primary_wake)
            else:
                # Don't force TEXT_ONLY_MODE = True permanently here
                logger.info("Microphone temporarily busy. Please wait a moment or try again.")
                return None

    def _listen_with_microphone(self, wake_phrases: List[str], language: str = "en-US") -> Optional[str]:
        """Attempt to listen using microphone and speech recognition."""
        if not self.microphone_available or not self.recognizer or not self.microphone:
            return None

        source = None
        try:
            source = self.microphone

            if self.calibrate_duration and self.calibrate_duration > 0:
                try:
                    with source:
                        self.recognizer.adjust_for_ambient_noise(source, duration=self.calibrate_duration)
                except Exception as e:
                    logger.debug(f"Ambient noise calibration skipped: {e}")

            with ignore_stderr():
                try:
                    with source as src:
                        # Safety check: if src.stream is None after __enter__, sr.Microphone will fail on __exit__
                        if not hasattr(src, 'stream') or src.stream is None:
                            logger.warning("Microphone stream failed to initialize. Hardware may be busy.")
                            # self.microphone_available = False # Removed to allow retry
                            # settings.TEXT_ONLY_MODE = True # Removed to allow retry
                            class DummyStream:
                                def stop_stream(self): pass
                                def close(self): pass
                            src.stream = DummyStream()
                            return None

                        audio = self.recognizer.listen(
                            src,
                            timeout=self.listen_timeout,
                            phrase_time_limit=self.phrase_time_limit
                        )
                except sr.WaitTimeoutError:
                    return None
                except Exception as e:
                    if "'NoneType' object has no attribute 'close'" in str(e):
                        logger.debug("PortAudio post-listen cleanup handled.")
                        return None
                    logger.debug(f"Listen error: {e}")
                    raise e

            try:
                # Primary Recognition
                text = ""
                try:
                    # Use show_all=False for clean single-best result
                    text = self.recognizer.recognize_google(
                        audio, language=language, show_all=False
                    )
                except sr.UnknownValueError:
                    text = ""
                
                # Check if we should try other languages if primary failed or returned noise
                if (not text or len(text.strip()) < 2) and getattr(settings, 'MULTILINGUAL_MODE', False):
                    # Try fallbacks
                    fallbacks = ["en-US", "bn-BD", "hi-IN"]
                    if language in fallbacks:
                        fallbacks.remove(language)
                    
                    for lang in fallbacks:
                        try:
                            logger.debug(f"Retrying recognition in {lang}...")
                            alt_text = self.recognizer.recognize_google(audio, language=lang)
                            if alt_text and len(alt_text.strip()) >= 2:
                                text = alt_text
                                language = lang
                                logger.info(f"Successfully recognized in {lang}: {text}")
                                break
                        except Exception:
                            continue

                if not text or len(text.strip()) < 2:
                    logger.debug("Could not understand audio (all languages failed)")
                    return None

                logger.info(f"Recognized ({language}): {text}")
                text_lower = text.lower()

                if wake_phrases:
                    for w in sorted(wake_phrases, key=len, reverse=True):
                        if w and w in text_lower:
                            # Keep the full text so the main loop can handle wake word detection
                            return text_lower

                    if getattr(settings, 'WAKE_WORD_REQUIRED', True):
                        return None
                    return text_lower

                return text_lower

            except sr.RequestError as e:
                logger.warning(f"Speech recognition request error (API maybe down): {e}")
                return None
            except Exception as e:
                logger.error(f"Recognition error: {e}")
                return None

        except Exception as e:
            logger.debug(f"Microphone error: {e}")
            raise e
        finally:
            # Ensure microphone is properly closed
            try:
                if source:
                    source.close()
            except Exception:
                pass

    def _text_input_fallback(self, wake_word: str) -> Optional[str]:
        """Fallback to console text input.
        
        In TEXT_ONLY_MODE:
        - Wake word is OPTIONAL (user can just type the command)
        - If wake word is present, it will be stripped
        - If wake word is NOT present, the full text is sent as the command
        """
        try:
            prompt = "Enter command: "
            text = input(prompt)
            if not text or text.strip() == "":
                return None
            
            text_lower = text.lower().strip()
            
            # If wake word is configured, try to strip it (but don't require it)
            if wake_word and wake_word.lower() in text_lower:
                # Strip the wake word and return the rest
                command = text_lower.replace(wake_word.lower(), '', 1).strip()
                logger.info(f"[TEXT_INPUT] Detected wake word '{wake_word}', command: '{command}'")
                return command if command else "hello"
            
            # Even if wake word is configured, if user didn't include it, send the command anyway
            # This allows both "jarvis hello" and just "hello" to work
            logger.info(f"[TEXT_INPUT] No wake word detected, processing command: '{text_lower}'")
            return text_lower
            
        except EOFError:
            logger.debug("EOF detected in text input")
            return None
        except Exception as e:
            logger.error(f"Error reading text input: {e}")
            return None