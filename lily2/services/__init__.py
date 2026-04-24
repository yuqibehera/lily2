# Services module

# Import only browser automation (pyaudio not required)
try:
    from .browser_automation import BrowserAutomation
except ImportError:
    BrowserAutomation = None

# Audio service requires pyaudio - make optional
try:
    from .audio_service import AudioProcessor, VoiceActivityDetector
except ImportError:
    AudioProcessor = None
    VoiceActivityDetector = None

# ElevenLabs service - make optional
try:
    from .elevenlabs_service import ElevenLabsService
except ImportError:
    ElevenLabsService = None
