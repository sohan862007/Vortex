# Vortex AI Assistant

A desktop-based voice-controlled AI assistant with a PyQt5 graphical interface. Vortex can answer questions, search the web, control applications, generate images, write content, and more — all through voice or text commands.

---

## Features

- **Voice Input/Output** — Speak commands using browser-based speech recognition; hear responses via Microsoft Edge TTS
- **General Chat** — Conversational AI powered by Groq (LLaMA 3.3-70B)
- **Real-Time Web Search** — Google search results summarized by AI
- **Application Control** — Open and close desktop applications
- **YouTube Playback** — Play songs/videos on YouTube
- **Google / YouTube Search** — Search and open results in browser
- **Content Writing** — Generate letters, emails, code and open them in Notepad
- **Image Generation** — Generate images via Stable Diffusion (Hugging Face)
- **System Commands** — Mute, unmute, volume up/down
- **Persistent Chat History** — Full conversation log stored in `Data/ChatLog.json`

---

## Project Structure

```
D:\vortex 5\
├── Main.py                           # Entry point / orchestrator
├── Requirements.txt                  # Python dependencies
├── .env                              # Environment variables / API keys
│
├── Backend\
│   ├── Model.py                      # Query classification (Cohere)
│   ├── Chatbot.py                    # Conversational AI (Groq)
│   ├── SpeechToText.py               # Voice input via Selenium + Web Speech API
│   ├── TextToSpeech.py               # Voice output via edge-tts + pygame
│   ├── RealtimeSearchEngine.py       # Google search + AI summarization
│   ├── Automation.py                 # App control, YouTube, content, system
│   └── ImageGeneration.py            # AI image generation (Hugging Face)
│
├── Frontend\
│   ├── GUI.py                        # PyQt5 graphical user interface
│   ├── Files\                        # Inter-process communication files
│   ├── Graphics\                     # UI assets (icons, GIFs)
│   └── __pycache__\                  # Compiled bytecode (auto-generated)
│
├── Data\                             # Runtime data & logs
│   ├── ChatLog.json                  # Conversation history
│   ├── speech.mp3                    # Latest TTS output
│   └── *.jpg / *.txt                # Generated images & content
│
└── .venv\                            # Python virtual environment
```

---

## Tech Stack

| Component | Technology |
|---|---|
| GUI Framework | PyQt5 |
| General Chat | Groq API (LLaMA 3.3-70B) |
| Query Classification | Cohere (command-r-plus) |
| Speech-to-Text | Selenium + Chrome Web Speech API |
| Text-to-Speech | edge-tts (Microsoft Edge) |
| Image Generation | Hugging Face Inference API (Stable Diffusion XL) |
| Web Search | googlesearch-python |
| Audio Playback | pygame |

---

## Installation

### Prerequisites

- Python 3.10+
- Google Chrome or Chromium browser
- Git (optional)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd "D:\vortex 5"

# Create and activate virtual environment (optional but recommended)
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r Requirements.txt
```

---

## Environment Setup

Create a `.env` file in the project root with the following variables:

| Variable | Description | Example |
|---|---|---|
| `CohereAPIKey` | API key for Cohere (query classification) | `your-cohere-key` |
| `GroqAPIKey` | API key for Groq (chat & search) | `your-groq-key` |
| `HuggingFaceAPIKey` | API key for Hugging Face (image generation) | `your-hf-key` |
| `Username` | Your name displayed in chat | `Sohan` |
| `Assistantname` | The assistant's name | `vortex` |
| `InputLanguage` | Speech recognition language code | `en` |
| `AssistantVoice` | Edge TTS voice identifier | `en-CA-claraNeural` |

> **Security:** Keep your `.env` file private. It is excluded from Git via `.gitignore`.

---

## Usage

```bash
.venv\Scripts\activate
python Main.py
```

1. A full-screen GUI appears with the Vortex logo and a microphone button
2. Click the microphone icon to start speaking
3. Speak your command (e.g., "what is the weather today", "open notepad", "play despacito")
4. The assistant processes the command and responds via voice and on-screen text
5. Click the microphone icon again to disable listening

### Example Commands

- `"who is the president of India"` — General knowledge question
- `"latest news about AI"` — Real-time web search
- `"open calculator"` — Open an application
- `"close notepad"` — Close an application
- `"play Believer"` — Play a song on YouTube
- `"generate an image of a sunset"` — AI image generation
- `"write a leave letter"` — Generate content and open in Notepad
- `"mute"` / `"volume up"` — System commands
- `"exit"` — Quit the assistant

---

## Architecture

### Backend vs Frontend

The project uses a **file-based inter-process communication** model:

- **Frontend** (`Frontend/GUI.py`) — PyQt5 GUI displaying chat and mic controls
- **Backend** (modules in `Backend/`) — Business logic for all AI and automation tasks
- **Main** (`Main.py`) — Orchestrator running a background thread that polls mic status and triggers execution

### Communication Flow

```
GUI (mic button click) → Mic.data → FirstThread → MainExecution()
     ↓                                        ↓
  SpeechRecognition ← voice input       Decision Model
     ↓                                        ↓
  Chatbot / Search / Automation  ←  classified query
     ↓
  TextToSpeech + Responses.data → GUI displays answer
```

### Threading

1. **FirstThread** (daemon) — Continuously polls `Frontend/Files/Mic.data` for mic state
2. **Main thread** — Runs the PyQt5 event loop

---

## Modules

| File | Purpose |
|---|---|
| `Main.py` | Entry point; initializes system, runs GUI + background listener loop |
| `Backend/Model.py` | Classifies user queries into categories (general, realtime, open, close, play, etc.) |
| `Backend/Chatbot.py` | Handles general conversation via Groq LLaMA with chat history |
| `Backend/SpeechToText.py` | Captures speech via Chrome's Web Speech API using Selenium |
| `Backend/TextToSpeech.py` | Converts text to speech via edge-tts and plays with pygame |
| `Backend/RealtimeSearchEngine.py` | Performs Google searches and summarizes results with Groq |
| `Backend/Automation.py` | Opens/closes apps, plays YouTube, writes content, handles system commands |
| `Backend/ImageGeneration.py` | Generates images from text prompts via Hugging Face / Stable Diffusion |
| `Frontend/GUI.py` | PyQt5 user interface with animated avatar, chat screen, and mic toggle |

---

## API Keys Required

- **[Groq](https://console.groq.com/)** — For chatbot and search summarization (free tier available)
- **[Cohere](https://dashboard.cohere.com/)** — For query classification (free trial available)
- **[Hugging Face](https://huggingface.co/settings/tokens)** — For image generation (free inference API)

---

## Notes

- The speech-to-text system requires **Google Chrome** installed (Selenium manages the driver automatically)
- First run may take a moment as ChromeDriver downloads and initializes
- Chat history grows unbounded in `Data/ChatLog.json` — periodically clear or archive it
- Image generation runs as a **subprocess** — it monitors `Frontend/Files/ImageGeneration.data` for triggers
- The animated avatar GIF (`Frontend/Graphics/Jarvis.gif`) can be replaced with your own
