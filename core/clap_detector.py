"""
Clap Detector — Real-Time Double-Clap Recognition
===================================================
Uses PyAudio to monitor microphone input in real-time.
Detects two sharp amplitude spikes (claps) within a time window.
Triggers registered callbacks on detection.
"""

import threading
import time
import numpy as np
from typing import Callable, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

# Safely import PyAudio
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except Exception as e:
    import traceback
    logger.error("Failed to import pyaudio:")
    logger.error(traceback.format_exc())
    PYAUDIO_AVAILABLE = False


class ClapDetector:
    def __init__(
        self,
        threshold: float = 0.15,
        min_gap: float = 0.10,
        max_gap: float = 0.70,
        cooldown: float = 2.0,
        sample_rate: int = 16000,
        block_size: int = 512,
    ):
        self.threshold = threshold
        self.min_gap = min_gap
        self.max_gap = max_gap
        self.cooldown = cooldown
        self.sample_rate = sample_rate
        self.block_size = block_size

        self._callback: Optional[Callable] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None

        # State for detection
        self._last_clap_time: float = 0.0
        self._last_trigger_time: float = 0.0
        self._clap_count: int = 0

    def on_double_clap(self, callback: Callable):
        """Register a callback function to invoke on double-clap detection."""
        self._callback = callback

    def start(self):
        """Start listening for claps in a background daemon thread."""
        if not PYAUDIO_AVAILABLE:
            logger.error("Cannot start clap detector — pyaudio not installed")
            return False

        if self._running:
            logger.warning("Clap detector already running")
            return True

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True, name="ClapDetector")
        self._thread.start()
        logger.info("✓ Clap detector started via PyAudio")
        return True

    def stop(self):
        """Stop the clap detection listener."""
        self._running = False
        logger.info("Clap detector stopped")

    def _process_audio_block(self, indata: np.ndarray):
        """Process a numpy array of audio samples to detect claps."""
        rms = np.sqrt(np.mean(indata**2))
        now = time.time()

        if rms > self.threshold:
            if (now - self._last_trigger_time) < self.cooldown:
                return

            gap = now - self._last_clap_time

            if self._clap_count == 0:
                self._clap_count = 1
                self._last_clap_time = now
            elif self._clap_count == 1 and self.min_gap <= gap <= self.max_gap:
                self._clap_count = 0
                self._last_trigger_time = now
                logger.info(f"🔊 DOUBLE CLAP DETECTED (gap={gap:.3f}s, rms={rms:.4f})")
                
                if self._callback:
                    threading.Thread(target=self._safe_callback, daemon=True, name="ClapAction").start()
            elif gap > self.max_gap:
                self._clap_count = 1
                self._last_clap_time = now

    def _safe_callback(self):
        """Execute the registered callback with error handling."""
        try:
            self._callback()
        except Exception as e:
            logger.error(f"Clap callback error: {e}", exc_info=True)

    def _listen_loop(self):
        """Main loop: open audio stream via PyAudio and process."""
        p = pyAudio_instance = pyaudio.PyAudio()
        try:
            stream = p.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.block_size
            )
            
            logger.info(f"Audio stream opened at {self.sample_rate}Hz")
            
            while self._running:
                try:
                    data = stream.read(self.block_size, exception_on_overflow=False)
                    indata = np.frombuffer(data, dtype=np.float32)
                    self._process_audio_block(indata)
                except Exception as e:
                    logger.warning(f"Audio read error: {e}")
                    time.sleep(0.1)

            stream.stop_stream()
            stream.close()
        except Exception as e:
            logger.error(f"PyAudio stream failed: {e}")
        finally:
            p.terminate()
            self._running = False

    def calibrate(self, duration: float = 3.0) -> float:
        """Record ambient noise for `duration` seconds and return suggested threshold."""
        if not PYAUDIO_AVAILABLE:
            return self.threshold

        logger.info(f"Calibrating ambient noise for {duration}s — please stay quiet...")
        p = pyaudio.PyAudio()
        try:
            stream = p.open(format=pyaudio.paFloat32, channels=1, rate=self.sample_rate, input=True, frames_per_buffer=self.block_size)
            frames = []
            
            for _ in range(0, int(self.sample_rate / self.block_size * duration)):
                data = stream.read(self.block_size, exception_on_overflow=False)
                frames.append(np.frombuffer(data, dtype=np.float32))
            
            stream.stop_stream()
            stream.close()
            
            recording = np.concatenate(frames)
            rms = np.sqrt(np.mean(recording**2))
            suggested = max(rms * 4.0, 0.05)
            logger.info(f"Ambient RMS: {rms:.4f}, Suggested threshold: {suggested:.4f}")
            self.threshold = suggested
            return suggested
        finally:
            p.terminate()
