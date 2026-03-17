from google import genai
from google.genai import types
import os
import asyncio
import functools

class GeminiLLM:
    def __init__(self):
        api_key = os.getenv("GENAI_API_KEY")
        self.client = genai.Client(
            api_key=api_key,
            http_options={'api_version': 'v1beta'}
        )
        self.model_name = "gemini-2.5-flash"
        
        self.config = types.GenerateContentConfig(
            system_instruction="You are a crisp, concise voice assistant. Max 3 sentences.",
            temperature=0.7
        )
        # Initialize Chat Session for persistent memory
        self.chat = self.client.chats.create(
            model=self.model_name,
            config=self.config
        )

    async def generate_stream(self, prompt: str):
        """
        Asynchronous generator that yields text chunks from Gemini.
        This maintains conversation history automatically.
        """
        loop = asyncio.get_running_loop()
        
        # Wrapped in partial for thread safety with the sync SDK
        func = functools.partial(
            self.chat.send_message_stream,
            message=prompt
        )

        # Start the stream in an executor
        stream = await loop.run_in_executor(None, func)
        
        for chunk in stream:
            if chunk.text:
                yield chunk.text