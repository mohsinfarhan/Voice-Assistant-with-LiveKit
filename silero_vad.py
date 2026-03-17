import torch
import numpy as np

class SileroVAD:
    """
    A Voice Activity Detection (VAD) wrapper using the Silero VAD model via PyTorch.
    Helps determine when a user speaks or finishes speaking.
    """
    def __init__(self):
        # 1. Load the Silero VAD model via torch hub natively
        self.model, utils = torch.hub.load(
            repo_or_dir='snakers4/silero-vad',
            model='silero_vad',
            force_reload=False,
            onnx=False
        )
        
        # Unpack the utility functions provided by Silero
        (self.get_speech_timestamps,
         self.save_audio,
         self.read_audio,
         self.VADIterator,
         self.collect_chunks) = utils
         
        # Setting the sample rate explicitly.
        # Note: Silero VAD expects 8000 or 16000 as sample rates.
        self.sample_rate = 16000

    # 3. Implement method
    def is_speech(self, audio_data: bytes) -> bool:
        """
        Analyzes an audio frame payload in bytes and returns True if speech is detected.
        
        Args:
            audio_data: Raw byte string of the audio frame usually received from LiveKit.
        """
        # Convert raw bytes (assuming 16-bit PCM commonly used by WebRTC/LiveKit) to numpy array
        audio_np = np.frombuffer(audio_data, dtype=np.int16)
        
        # Normalize the audio for PyTorch model (int16 range to float32 -1.0 to 1.0)
        audio_float32 = audio_np.astype(np.float32) / 32768.0
        
        # Convert the float numpy array into a torch Tensor
        tensor = torch.from_numpy(audio_float32)

        # Ensure tensor is fed properly with batch dimension
        # The model returns a probability of speech (0.0 to 1.0)
        confidence = self.model(tensor, self.sample_rate).item()
        
        # typically 0.5 is a standard confidence threshold for VAD recognition
        threshold = 0.5

        if confidence > threshold:
            return True
        return False
