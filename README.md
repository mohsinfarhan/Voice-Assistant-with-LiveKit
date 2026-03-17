# Voice Assistant

A real-time, low-latency voice assistant powered by LiveKit, Deepgram, Gemini, and Cartesia. This assistant features natural speech interaction with barge-in capabilities, allowing for fluid conversations.

## 🚀 Features

- **Real-time Transcription**: Powered by Deepgram Nova-2 for fast and accurate speech-to-text.
- **Intelligent Response**: Uses Google Gemini 2.0 Flash for concise and context-aware replies.
- **High-Quality Synthesis**: Leverages Cartesia's Sonic-English model for natural-sounding voice output.
- **Voice Activity Detection (VAD)**: Integrated Silero VAD for precise start/end of speech detection.
- **Barge-in Support**: The agent intelligently stops speaking when it detects user speech.
- **Low Latency**: Built on LiveKit's WebRTC infrastructure for minimal delay.

## 🏗️ Architecture

The project is structured as a modular pipeline:

- `stt/`: Speech-to-Text implementation using Deepgram.
- `llm/`: Large Language Model integration with Gemini.
- `tts/`: Text-to-Speech synthesis using Cartesia.
- `vad/`: Voice Activity Detection using Silero.
- `agent.py`: Core orchestration logic managing the interaction loop and LiveKit room events.
- `main.py`: Entry point for starting the agent.

## 🛠️ Prerequisites

You will need API keys from the following services:

- [LiveKit](https://livekit.io/) (URL, API Key, and Secret)
- [Deepgram](https://deepgram.com/)
- [Google AI Studio](https://aistudio.google.com/) (Gemini API)
- [Cartesia](https://cartesia.ai/)

## ⚙️ Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd voice-assistant
   ```

2. **Environment Variables**:
   Create a `.env` file in the root directory and add your credentials:
   ```env
   LIVEKIT_URL=your_livekit_url
   LIVEKIT_API_KEY=your_api_key
   LIVEKIT_API_SECRET=your_api_secret
   DEEPGRAM_API_KEY=your_deepgram_key
   GENAI_API_KEY=your_gemini_key
   CARTESIA_API_KEY=your_cartesia_key
   ```

3. **Install Dependencies**:
   Using `uv` (recommended):
   ```bash
   uv sync
   ```
   Or using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

## 🏃 Usage

Run the voice assistant using:

```bash
python main.py
```

The agent will connect to the configured LiveKit room and start listening for audio.

## 📂 Project Structure

```text
voice-assistant/
├── llm/                # Gemini LLM integration
├── pipeline/           # Reserved for future pipeline enhancements
├── stt/                # Deepgram STT integration
├── tts/                # Cartesia TTS integration
├── vad/                # Silero VAD implementation
├── agent.py            # Main VoiceAgent class logic
├── main.py             # Script entry point
├── pyproject.toml      # Project configuration and dependencies
└── README.md           # This file
```
