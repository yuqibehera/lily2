"""
Audio Processing Service
Handles microphone input, audio playback, and audio stream management
"""
import pyaudio
import wave
import asyncio
import threading
from queue import Queue
from typing import Optional, Callable
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class AudioProcessor:
    """
    Advanced Audio Processing System
    Manages audio input/output, streaming, and processing
    """
    
    def __init__(self):
        self.audio = pyaudio.PyAudio()
        self.input_stream: Optional[pyaudio.Stream] = None
        self.output_stream: Optional[pyaudio.Stream] = None
        self.is_recording = False
        self.is_playing = False
        self.audio_callback: Optional[Callable] = None
        self.playback_queue = Queue()
        
        # Audio configuration
        self.sample_rate = settings.SAMPLE_RATE
        self.channels = settings.CHANNELS
        self.chunk_size = settings.CHUNK_SIZE
        self.format = pyaudio.paInt16
        
    def _get_input_device_index(self) -> Optional[int]:
        """Find a valid input device index"""
        try:
            # Try default first
            default_info = self.audio.get_default_input_device_info()
            return default_info['index']
        except Exception:
            # If default fails, search for first valid device
            logger.warning("Default input device not found. Searching for available devices...")
            for i in range(self.audio.get_device_count()):
                try:
                    info = self.audio.get_device_info_by_index(i)
                    if info['maxInputChannels'] >= self.channels:
                        logger.info(f"Found valid input device: {info['name']} (Index: {i})")
                        return i
                except Exception:
                    continue
            return None

    def start_recording(self, callback: Callable):
        """
        Start recording audio from microphone
        
        Args:
            callback: Function to call with audio chunks
        """
        if self.is_recording:
            logger.warning("Already recording")
            return
        
        try:
            self.audio_callback = callback
            
            device_index = self._get_input_device_index()
            if device_index is None:
                raise RuntimeError("No valid input device found")
            
            self.input_stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_input_callback
            )
            
            self.input_stream.start_stream()
            self.is_recording = True
            logger.info(f"Started recording audio (Device Index: {device_index})")
            
        except Exception as e:
            logger.error(f"Error starting recording: {e}")
            raise
    
    def stop_recording(self):
        """Stop recording audio"""
        if not self.is_recording:
            return
        
        try:
            if self.input_stream:
                self.input_stream.stop_stream()
                self.input_stream.close()
                self.input_stream = None
            
            self.is_recording = False
            logger.info("Stopped recording audio")
            
        except Exception as e:
            logger.error(f"Error stopping recording: {e}")
    
    def _audio_input_callback(self, in_data, frame_count, time_info, status):
        """
        PyAudio callback for audio input
        
        Args:
            in_data: Audio data from microphone
        """
        if self.audio_callback:
            # Run callback in separate thread to avoid blocking
            threading.Thread(
                target=lambda: asyncio.run(self.audio_callback(in_data))
            ).start()
        
        return (None, pyaudio.paContinue)
    
    def _get_output_device_index(self) -> Optional[int]:
        """Find a valid output device index"""
        try:
            # Try default first
            default_info = self.audio.get_default_output_device_info()
            return default_info['index']
        except Exception:
            # If default fails, search for first valid device
            logger.warning("Default output device not found. Searching for available devices...")
            for i in range(self.audio.get_device_count()):
                try:
                    info = self.audio.get_device_info_by_index(i)
                    if info['maxOutputChannels'] > 0:
                        logger.info(f"Found valid output device: {info['name']} (Index: {i})")
                        return i
                except Exception:
                    continue
            return None

    def play_audio(self, audio_data: bytes):
        """
        Play audio data through speakers
        
        Args:
            audio_data: Audio bytes to play
        """
        try:
            if not self.output_stream:
                device_index = self._get_output_device_index()
                if device_index is None:
                    logger.error("No valid output device found for playback")
                    return

                self.output_stream = self.audio.open(
                    format=self.format,
                    channels=self.channels,
                    rate=self.sample_rate,
                    output=True,
                    output_device_index=device_index
                )
                logger.info(f"Initialized audio output (Device Index: {device_index})")
            
            self.output_stream.write(audio_data)
            logger.debug("Played audio chunk")
            
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
    
    async def play_audio_async(self, audio_data: bytes):
        """
        Async wrapper for playing audio
        
        Args:
            audio_data: Audio bytes to play
        """
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.play_audio, audio_data)
    
    def save_audio(self, audio_data: bytes, filename: str):
        """
        Save audio data to WAV file
        
        Args:
            audio_data: Audio bytes to save
            filename: Output filename
        """
        try:
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_data)
            
            logger.info(f"Saved audio to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving audio: {e}")
    
    def cleanup(self):
        """Clean up audio resources"""
        try:
            self.stop_recording()
            
            if self.output_stream:
                self.output_stream.stop_stream()
                self.output_stream.close()
                self.output_stream = None
            
            self.audio.terminate()
            logger.info("Audio processor cleaned up")
            
        except Exception as e:
            logger.error(f"Error cleaning up audio: {e}")


class VoiceActivityDetector:
    """
    Voice Activity Detection
    Detects when user is speaking vs silence
    """
    
    def __init__(self, threshold: float = 500.0):
        self.threshold = threshold
        self.is_speaking = False
        
    def detect(self, audio_chunk: bytes) -> bool:
        """
        Detect if audio chunk contains speech
        
        Args:
            audio_chunk: Audio data to analyze
        
        Returns:
            True if speech detected
        """
        # Convert bytes to integers
        audio_ints = [int.from_bytes(audio_chunk[i:i+2], 'little', signed=True) 
                      for i in range(0, len(audio_chunk), 2)]
        
        # Calculate RMS (Root Mean Square) energy
        rms = sum(x**2 for x in audio_ints) / len(audio_ints)
        rms = rms ** 0.5
        
        # Compare to threshold
        self.is_speaking = rms > self.threshold
        return self.is_speaking
