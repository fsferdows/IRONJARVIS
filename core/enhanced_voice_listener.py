"""
Enhanced Voice Listener - Improved Speech Recognition for JARVIS
This module provides enhanced voice listening with better accuracy
"""

import os
import threading
import time
import logging
import json
import requests
from typing import Optional, List, Union

logger = logging.getLogger(__name__)

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False
    sr = None


class EnhancedVoiceListener:
    """Advanced speech recognition with noise filtering and accuracy improvements."""

    def __init__(self, voice_interface=None):
        """Initialize enhanced listener with reference to main voice interface."""
        self.voice_interface = voice_interface
        self.recognizer = None
        self.microphone = None
        self.is_listening = False
        self.last_text = ""
        self.noise_samples = []
        
        # Groq API for Fast STT
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        self.use_groq = bool(self.groq_api_key)
        
        self.last_calibration_time = 0
        self.calibration_interval = 60  # Calibrate every 60 seconds
        
        if SR_AVAILABLE and sr:
            try:
                self.recognizer = sr.Recognizer()
                self._configure_for_accuracy()
            except Exception as e:
                logger.warning(f"Failed to initialize enhanced listener: {e}")

    def _configure_for_accuracy(self):
        """Configure recognizer for maximum speech accuracy."""
        if not self.recognizer:
            return
            
        # ===== PRECISION TUNING FOR VOICE ACCURACY =====
        
        # 1. PAUSE THRESHOLD (seconds)
        #    - How long to wait for silence before ending recognition
        #    - LOWER = catches quick commands, more responsive
        #    - HIGHER = waits for more complete thoughts
        # OPTIMIZED: 0.4 seconds (ultra-fast responses)
        self.recognizer.pause_threshold = 0.4
        
        # 2. NON-SPEAKING DURATION (seconds)
        #    - How much silence is OK between words in one command
        #    - LOWER = each word is separate command
        #    - HIGHER = wait longer for speech to resume
        # OPTIMIZED: 0.2 seconds (faster phrase detection)
        self.recognizer.non_speaking_duration = 0.2
        
        # 3. PHRASE THRESHOLD
        #    - Minimum signal strength to register as speech start
        #    - LOWER = more sensitive, picks up quiet speech
        #    - HIGHER = ignores background noise
        # OPTIMIZED: 0.15 (balanced)
        self.recognizer.phrase_threshold = 0.15
        
        # 4. ENERGY THRESHOLD (raw value)
        #    - Baseline sound level to detect speech
        #    - LOWER = more sensitive to quiet voices
        #    - HIGHER = ignores background noise
        # OPTIMIZED: 250 (balanced noise rejection)
        self.recognizer.energy_threshold = 250
        
        # 5. DYNAMIC ENERGY RATIO
        #    - How much to adjust based on background noise
        #    - LOWER = less adaptive, may miss speech in noise
        #    - HIGHER = more adaptive to environment
        # OPTIMIZED: 1.2 (moderate adaptation)
        self.recognizer.dynamic_energy_ratio = 1.2
        
        logger.info("✓ Enhanced voice listener configured for maximum accuracy")

    def listen_with_noise_cancellation(
        self,
        wake_phrases: Optional[List[str]] = None,
        language: str = "en-US",
        timeout: float = 8,
        phrase_time_limit: float = 15
    ) -> Optional[str]:
        """
        Listen for speech with noise cancellation and accuracy improvements.
        Handles PortAudio conflicts and 'NoneType' stream errors gracefully.
        """
        if not self.recognizer:
            return None
        
        if not self.voice_interface or not self.voice_interface.microphone_available:
            return None
        
        audio = None
        source = self.voice_interface.microphone
        
        if source is None:
            logger.warning("Microphone object is None. Check PortAudio installation.")
            return None

        try:
            self.is_listening = True
            
            # Use manual enter/exit for more robust error handling of the PortAudio stream
            try:
                # entering source context manually to catch NoneType errors in stream creation
                source.__enter__()
            except Exception as e:
                if "'NoneType' object has no attribute" in str(e):
                    logger.debug("Microphone stream failed to initialize (Hardware Busy).")
                else:
                    logger.warning(f"Microphone entry failed: {e}")
                return None

            try:
                # STEP 1: Ambient noise calibration
                current_time = time.time()
                if current_time - self.last_calibration_time > self.calibration_interval:
                    try:
                        self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                        self.last_calibration_time = current_time
                    except Exception:
                        pass
                
                # STEP 2: Listen for audio
                try:
                    audio = self.recognizer.listen(
                        source,
                        timeout=timeout,
                        phrase_time_limit=phrase_time_limit
                    )
                except Exception:
                    # Timeout or no speech detected
                    pass
                    
            finally:
                # SAFE EXIT: Prevent 'NoneType' object has no attribute 'close'
                try:
                    # check if stream exists before trying to close via __exit__
                    if hasattr(source, 'stream') and source.stream is not None:
                        source.__exit__(None, None, None)
                    else:
                        # manually clear context flags if stream never opened
                        if hasattr(source, 'audio'):
                            try: source.audio.terminate() 
                            except: pass
                except Exception:
                    pass
            
            self.is_listening = False
            
            if audio is None:
                return None

            # STEP 3: Recognize speech
            return self._recognize_with_fallback(
                audio,
                wake_phrases,
                language
            )
            
        except Exception as e:
            # Catch remaining errors (like PaMacCore hardware crashes)
            if "Unspecified Audio Hardware Error" in str(e) or "err=" in str(e):
                logger.debug(f"Hardware conflict handled: {e}")
            else:
                logger.warning(f"Enhanced listening error: {e}")
            return None

    def _recognize_with_fallback(
        self,
        audio,
        wake_phrases: Optional[List[str]],
        primary_language: str
    ) -> Optional[str]:
        """
        Attempt recognition with multiple strategies and languages.
        """
        if not self.recognizer or not SR_AVAILABLE:
            return None
        
        results = {}
        
        # STRATEGY 0: Groq Whisper (Ultra-Fast API Path)
        if self.use_groq and self.groq_api_key:
            try:
                logger.debug("Attempting Groq Whisper transcription...")
                # Groq requires wav format
                import io
                wav_data = audio.get_wav_data()
                
                # Use requests to hit Groq API
                headers = {"Authorization": f"Bearer {self.groq_api_key}"}
                files = {
                    "file": ("audio.wav", wav_data, "audio/wav"),
                    "model": (None, "whisper-large-v3"),
                    "response_format": (None, "json")
                }
                
                start_time = time.time()
                response = requests.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers=headers,
                    files=files,
                    timeout=5
                )
                
                if response.status_code == 200:
                    text = response.json().get("text", "")
                    if text and len(text.strip()) >= 2:
                        results["groq"] = text
                        logger.info(f"⚡ Recognized (Groq Whisper) [{int((time.time()-start_time)*1000)}ms]: {text}")
                        # If Groq is successful, we can skip other strategies for speed
                        return self._finalize_text(text, wake_phrases)
                else:
                    logger.debug(f"Groq API error: {response.status_code} - {response.text}")
            except Exception as e:
                logger.debug(f"Groq transcription failed: {e}")

        # STRATEGY 1: Primary language
        try:
            text = self.recognizer.recognize_google(  # type: ignore
                audio,
                language=primary_language,
                show_all=False
            )
            if text and len(text.strip()) >= 2:
                results[primary_language] = text
                logger.info(f"✓ Recognized ({primary_language}): {text}")
        except Exception:
            logger.debug(f"Could not understand audio in {primary_language}")
        
        # STRATEGY 2: Fallback languages if primary failed or too short
        if not results or all(len(v) < 5 for v in results.values()):
            fallback_langs = {
                "en-US": ["bn-BD", "hi-IN", "en-GB"],
                "bn-BD": ["en-US", "hi-IN"],
                "hi-IN": ["en-US", "bn-BD"]
            }
            
            target_langs = fallback_langs.get(primary_language, [])
            for lang in target_langs:
                try:
                    text = self.recognizer.recognize_google(  # type: ignore
                        audio,
                        language=lang,
                        show_all=False
                    )
                    if text and len(text.strip()) >= 2:
                        results[lang] = text
                        logger.info(f"✓ Recognized ({lang} fallback): {text}")
                        if len(text.strip()) > 10:
                            break
                except Exception:
                    continue
        
        # Select best result and process wake phrase
        if not results:
            logger.debug("No recognition results from any language")
            return None
        
        # Use first successful result (primary language preferred)
        recognized_text = list(results.values())[0]
        return self._finalize_text(recognized_text, wake_phrases)

    def _finalize_text(self, text: str, wake_phrases: Optional[List[str]]) -> Optional[str]:
        """Process wake phrases and normalize final text.
        
        Respects WAKE_WORD_REQUIRED setting:
        - If WAKE_WORD_REQUIRED=True  → only respond when wake phrase detected
        - If WAKE_WORD_REQUIRED=False → respond to ALL speech (real-time conversational mode)
        """
        text_lower = text.lower().strip()
        wake_word_required = os.getenv('WAKE_WORD_REQUIRED', 'False').lower() == 'true'

        if wake_phrases:
            for phrase in sorted(wake_phrases, key=len, reverse=True):
                if phrase and phrase.lower() in text_lower:
                    logger.info(f"✓ Wake phrase detected: '{phrase}' in '{text_lower}'")
                    # Strip the wake phrase from the command text
                    cleaned = text_lower
                    for p in sorted(wake_phrases, key=len, reverse=True):
                        cleaned = cleaned.replace(p.lower(), '').strip()
                    return cleaned if cleaned else text_lower

            # Wake phrase NOT detected
            if wake_word_required:
                # Strict mode: silently ignore
                return None
            else:
                # Conversational mode: pass ALL speech through
                logger.info(f"✓ Conversational mode — processing: '{text_lower}'")
                return text_lower

        return text_lower

    def continuous_listen(
        self,
        wake_phrases: Optional[List[str]] = None,
        language: str = "en-US",
        on_command_callback=None,
        stop_event=None
    ):
        """
        Continuous listening loop in background thread.
        """
        def listen_loop():
            while stop_event is None or not stop_event.is_set():
                try:
                    command = self.listen_with_noise_cancellation(
                        wake_phrases=wake_phrases,
                        language=language
                    )
                    
                    if command and on_command_callback:
                        on_command_callback(command)
                    
                    time.sleep(0.2)  # Brief pause between listens
                
                except Exception as e:
                    logger.error(f"Error in continuous listen loop: {e}")
                    time.sleep(1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        return thread


# Helper function to enhance existing voice interface
def enhance_voice_interface(voice_interface):
    if not hasattr(voice_interface, 'enhanced_listen'):
        enhanced = EnhancedVoiceListener(voice_interface)
        voice_interface.enhanced_listener = enhanced
        voice_interface.enhanced_listen = enhanced.listen_with_noise_cancellation
        logger.info("✓ Voice interface enhanced with improved listening")
