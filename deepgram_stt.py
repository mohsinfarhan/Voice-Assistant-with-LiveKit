import logging
import os
from deepgram import DeepgramClient

logger = logging.getLogger("stt.deepgram")

class DeepgramSTT:
    """
    Handles buffered transcription for segmented speech.
    """
    def __init__(self):
        self.api_key = os.getenv("DEEPGRAM_API_KEY")
        if not self.api_key:
            raise ValueError("DEEPGRAM_API_KEY not set")
        self.client = DeepgramClient(api_key=self.api_key)

    async def transcribe(self, audio_bytes: bytes) -> str | None:
        """
        Transcribes a segment of raw audio bytes using Nova-2.
        """
        try:
            # Using the REST API for buffered segment transcription
            # Options are passed directly as keyword arguments in SDK v6+
            response = await self.client.listen.v("1").media.transcribe_file(
                {"buffer": audio_bytes},
                model="nova-2",
                language="en-US",
                encoding="linear16",
                sample_rate=16000,
                smart_format=True
            )
            
            transcript = response.results.channels[0].alternatives[0].transcript.strip()
            
            if transcript:
                logger.info(f"Deepgram transcript: {transcript}")
                return transcript
            return None
        except Exception as e:
            logger.error(f"Deepgram transcription error: {e}")
            return None