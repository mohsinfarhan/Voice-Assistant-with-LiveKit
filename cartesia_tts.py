import os
import asyncio
from cartesia import Cartesia

class CartesiaTTS:
    def __init__(self):
        self.api_key = os.getenv("CARTESIA_API_KEY")
        if not self.api_key:
            raise ValueError("CARTESIA_API_KEY environment variable is not set.")
            
        self.client = Cartesia(api_key=self.api_key)
        self.model_id = "sonic-english"
        self.voice_id = "a0e99841-438c-4a64-b679-ae501e7d6091"

    async def synthesize(self, text: str) -> bytes:
        output_format = {
            "container": "raw",
            "encoding": "pcm_s16le",
            "sample_rate": 24000
        }

        def _fetch_audio() -> bytes:
            audio_generator = self.client.tts.sse(
                model_id=self.model_id,
                transcript=text,
                voice={
                    "mode": "id",
                    "id": self.voice_id
                },
                output_format=output_format
            )
            
            full_audio = b""
            for chunk in audio_generator:
                # Access the audio attribute directly from the ChunkEvent object
                if hasattr(chunk, 'audio') and chunk.audio is not None:
                    full_audio += chunk.audio
            return full_audio

        loop = asyncio.get_running_loop()
        try:
            return await loop.run_in_executor(None, _fetch_audio)  # type: ignore
        except Exception as e:
            print(f"Cartesia Synthesis Error: {e}")
            raise

    async def synthesize_stream(self, text: str):
        output_format = {"container": "raw", "encoding": "pcm_s16le", "sample_rate": 24000}
        # Create the generator in a thread to prevent blocking
        def _get_gen():
            return self.client.tts.sse(
                model_id=self.model_id,
                transcript=text,
                voice={"mode": "id", "id": self.voice_id},
                output_format=output_format
            )
        loop = asyncio.get_running_loop()
        audio_generator = await loop.run_in_executor(None, _get_gen)  # type: ignore
        for chunk in audio_generator:
            if hasattr(chunk, 'audio') and chunk.audio:
                yield chunk.audio