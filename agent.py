import asyncio
import logging
import os
import numpy as np
from livekit import rtc, api
from stt.deepgram_stt import DeepgramSTT
from llm.gemini_llm import GeminiLLM
from tts.cartesia_tts import CartesiaTTS
from vad.silero_vad import SileroVAD

logger = logging.getLogger("agent")

class VoiceAgent:
    def __init__(self):
        self.room = rtc.Room()
        self.stt = DeepgramSTT()
        self.llm = GeminiLLM()
        self.tts = CartesiaTTS()
        self.vad = SileroVAD()

        self.audio_source = rtc.AudioSource(24000, 1)
        self.audio_track = None
        
        self.livekit_url = os.getenv("LIVEKIT_URL")
        self.livekit_api_key = os.getenv("LIVEKIT_API_KEY")
        self.livekit_api_secret = os.getenv("LIVEKIT_API_SECRET")
        self.agent_identity = "python-voice-assistant"

        # Track the current response task for interruption
        self._response_task = None
        self._is_agent_talking = False
        self._setup_event_listeners()

    def _setup_event_listeners(self):
        @self.room.on("track_subscribed")
        def on_track_subscribed(track, publication, participant):
            if track.kind == rtc.TrackKind.KIND_AUDIO:
                asyncio.create_task(self.process_audio(track))

    async def connect(self, room_name: str):
        token = api.AccessToken(self.livekit_api_key, self.livekit_api_secret) \
            .with_identity(self.agent_identity) \
            .with_grants(api.VideoGrants(room_join=True, room=room_name)) \
            .to_jwt()

        await self.room.connect(self.livekit_url, token)
        self.audio_track = rtc.LocalAudioTrack.create_audio_track("agent-mic", self.audio_source)
        options = rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE)
        await self.room.local_participant.publish_track(self.audio_track, options)

    VAD_CHUNK_SAMPLES = 512
    VAD_CHUNK_BYTES = VAD_CHUNK_SAMPLES * 2
    SILENCE_CHUNKS_THRESHOLD = 15

    async def process_audio(self, track: rtc.Track):
        stream = rtc.AudioStream(track)
        frame_buffer = bytearray()
        speech_buffer = bytearray()
        is_speaking = False
        silence_count = 0

        async for frame_event in stream:
            audio_bytes = self._convert_to_pcm16_mono(frame_event.frame)
            if not audio_bytes: continue
            
            frame_buffer.extend(audio_bytes)

            while len(frame_buffer) >= self.VAD_CHUNK_BYTES:
                chunk = bytes(frame_buffer[:self.VAD_CHUNK_BYTES])
                del frame_buffer[:self.VAD_CHUNK_BYTES]

                if self.vad.is_speech(chunk):
                    # BARGE-IN: If agent is speaking and user starts talking, stop the agent
                    if not is_speaking:
                        is_speaking = True
                        self._interrupt_agent() 
                        speech_buffer = bytearray()
                    speech_buffer.extend(chunk)
                    silence_count = 0
                elif is_speaking:
                    speech_buffer.extend(chunk)
                    silence_count += 1
                    if silence_count >= self.SILENCE_CHUNKS_THRESHOLD:
                        transcript = await self.stt.transcribe(bytes(speech_buffer))
                        if transcript:
                            # Cancel previous response if it's still running
                            if self._response_task:
                                self._response_task.cancel()
                            self._response_task = asyncio.create_task(self.handle_transcript(transcript))
                        is_speaking = False
                        silence_count = 0

    def _interrupt_agent(self):
        """Immediately silences the agent and stops current generation."""
        if self._response_task and not self._response_task.done():
            self._response_task.cancel()
            logger.info("Agent interrupted by user speech.")
        
        # Note: Since .clear() is missing, cancellation of the handle_transcript
        # task prevents new frames from being sent. To flush existing 
        # buffered audio in the FFI, we rely on task cancellation.

    def _convert_to_pcm16_mono(self, frame: rtc.AudioFrame) -> bytes:
        audio_int16 = np.frombuffer(frame.data, dtype=np.int16)
        if frame.num_channels > 1:
            audio_int16 = audio_int16.reshape(-1, frame.num_channels).mean(axis=1).astype(np.int16)
        if frame.sample_rate == 48000:
            audio_int16 = audio_int16[::3]
        elif frame.sample_rate == 16000:
            pass # VAD expects 16kHz
        return audio_int16.tobytes()

    async def handle_transcript(self, transcript: str):
        try:
            self._is_agent_talking = True
            sentence_buffer = ""
            punctuations = (".", "!", "?", ",", ";")

            async for text_chunk in self.llm.generate_stream(transcript):
                sentence_buffer += text_chunk
                
                # If we hit a natural pause, synthesize the buffered sentence
                if any(p in text_chunk for p in punctuations):
                    clean_text = sentence_buffer.strip()
                    if clean_text:
                        async for audio_chunk in self.tts.synthesize_stream(clean_text):
                            samples = len(audio_chunk) // 2
                            frame = rtc.AudioFrame(audio_chunk, 24000, 1, samples)
                            await self.audio_source.capture_frame(frame)
                    sentence_buffer = "" # Clear for next sentence

            # Handle any remaining text in buffer
            if sentence_buffer.strip():
                async for audio_chunk in self.tts.synthesize_stream(sentence_buffer.strip()):
                    samples = len(audio_chunk) // 2
                    frame = rtc.AudioFrame(audio_chunk, 24000, 1, samples)
                    await self.audio_source.capture_frame(frame)

        except asyncio.CancelledError:
            logger.info("Response task cancelled.")
        finally:
            self._is_agent_talking = False

    async def listen(self):
        while True: await asyncio.sleep(1)