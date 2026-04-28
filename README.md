# EVA — Your JARVIS-Inspired AI Assistant

```
  ███████╗██╗   ██╗ █████╗
  ██╔════╝██║   ██║██╔══██╗
  █████╗  ██║   ██║███████║
  ██╔══╝  ╚██╗ ██╔╝██╔══██║
  ███████╗ ╚████╔╝ ██║  ██║
  ╚══════╝  ╚═══╝  ╚═╝  ╚═╝
```

**EVA** is an intelligent AI assistant and agent for Linux, inspired by JARVIS from Iron Man. It combines voice interaction, system control, web integration, AI-powered reasoning, and productivity tools into a modular, extensible platform.

---

## Features

### 1. Voice Interaction
- **Speech Recognition** — Google Speech API or CMU Sphinx (offline)
- **Text-to-Speech** — pyttsx3 (offline) or ElevenLabs (premium voices)
- **Wake-Word Detection** — "Hey EVA" activation with continuous listening
- **Multilingual Support** — configurable language setting

### 2. System Control
- **App Launcher** — launch/close any Linux application by name
- **File Operations** — list, search, open, preview, delete files
- **Media Playback** — play/pause/stop via MPRIS (playerctl)
- **Volume Control** — set volume, mute/unmute via PulseAudio
- **YouTube** — search and open YouTube videos
- **System Info** — CPU, memory, disk usage

### 3. Web & Online Integration
- **Web Search** — DuckDuckGo search with formatted results
- **News** — RSS feed aggregation (BBC, TechCrunch, Hacker News, etc.)
- **Weather** — real-time weather via Open-Meteo (free, no API key needed)
- **Email** — send emails via SMTP

### 4. AI-Powered Brain
- **Google Gemini** — recommended for free tier usage
- **OpenAI** — GPT-4o-mini and other models
- **NVIDIA NIM** — cloud inference with Meta Llama and other models
- **Contextual Reasoning** — maintains conversation history
- **Tool Registry** — extensible tool system for autonomous actions
- **Fallback Mode** — basic responses when no API key is configured

### 5. Productivity Tools
- **Word Documents** — create `.docx` files with titles and content
- **Spreadsheets** — create `.xlsx` files with headers and data
- **Presentations** — create `.pptx` slide decks
- **HTML Pages** — generate styled HTML pages
- **Code Execution** — run Python code and shell commands
- **Code Analysis** — basic static analysis of Python files

### 6. Plugin Architecture
- **Modular Design** — each feature is a self-contained plugin
- **Event Bus** — pub/sub system for inter-module communication
- **External Plugins** — load custom plugins from `~/.eva/plugins/`
- **Hot-swappable AI** — switch LLM providers at runtime

---

## Installation

### Prerequisites

- **Python 3.10+**
- **Linux** (Ubuntu/Debian recommended)
- **System packages** (for voice features):

```bash
sudo apt update
sudo apt install -y portaudio19-dev python3-pyaudio espeak playerctl
```

### Install EVA

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/eva.git
cd eva

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install EVA
pip install -e .

# Install dev dependencies (optional)
pip install -e ".[dev]"
```

### Configure API Keys

```bash
# Initialize config directory
eva init

# Set your preferred AI provider API key
export EVA_AI_GEMINI_API_KEY='your-gemini-api-key'
# OR
export EVA_AI_OPENAI_API_KEY='your-openai-api-key'
# OR
export EVA_AI_NVIDIA_API_KEY='your-nvidia-nim-api-key'
```

Or copy the example environment file:

```bash
cp .env.example .env
# Edit .env with your API keys
```

---

## Usage

### Interactive Mode (REPL)

```bash
# Start EVA
eva

# With voice mode enabled
eva --voice

# With a specific AI provider
eva --provider openai

# With debug logging
eva --debug
```

### Single Commands

```bash
# Ask a question
eva ask "What is quantum computing?"

# Search the web
eva search "latest Python releases"

# Get weather
eva weather "New York"

# Get news
eva news techcrunch

# Show status
eva status

# Show configuration
eva config
```

### Interactive Commands

Once in the EVA REPL (`EVA>`), you can use:

#### System Control
```
open chrome              # Launch Chrome browser
open spotify             # Launch Spotify
close firefox            # Close Firefox
list files ~/Documents   # List files in a directory
search files report      # Search for files named "report"
preview ~/notes.txt      # Preview a text file
system info              # Show CPU, memory, disk info
running apps             # List running applications
```

#### Media
```
play ~/Music/song.mp3    # Play a local audio file
play lofi hip hop        # Search and play on YouTube
pause                    # Pause playback
resume                   # Resume playback
next track               # Skip to next track
volume 75                # Set volume to 75%
mute                     # Toggle mute
now playing              # Show current track info
```

#### Web
```
search Python tutorials   # Web search
google machine learning   # Web search (alias)
news                      # Get BBC headlines
news hackernews           # Get Hacker News
weather London            # Get weather for London
open website github.com   # Open a website
```

#### Productivity
```
create document report | Q4 Report | Sales increased by 20%
create spreadsheet data | Name,Age,City
create presentation slides | Project Overview
create html page | My Page | <p>Hello World</p>
run python print('hello')
run command ls -la
analyze ~/project/main.py
```

#### AI & Chat
```
What is the meaning of life?       # AI conversation
Explain Docker containers          # AI explanation
Write a Python sorting algorithm   # Code generation
clear context                      # Clear conversation history
switch provider openai             # Switch AI provider
ai status                          # Show AI brain status
```

#### System
```
help                    # Show all commands
status                  # Show system status
history                 # Show conversation history
exit / quit / bye       # Shut down EVA
```

---

## Configuration

EVA uses a layered configuration system:

1. **Defaults** — built-in sensible defaults
2. **Config File** — `~/.eva/config.json`
3. **Environment Variables** — override any setting with `EVA_*` prefix

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `EVA_AI_PROVIDER` | AI provider | `gemini` |
| `EVA_AI_GEMINI_API_KEY` | Gemini API key | — |
| `EVA_AI_OPENAI_API_KEY` | OpenAI API key | — |
| `EVA_AI_NVIDIA_API_KEY` | NVIDIA NIM API key | — |
| `EVA_AI_MODEL` | Model name | `gemini-2.0-flash` |
| `EVA_VOICE_ENABLED` | Enable voice | `true` |
| `EVA_VOICE_WAKE_WORD` | Wake phrase | `hey eva` |
| `EVA_VOICE_TTS_ENGINE` | TTS engine | `pyttsx3` |
| `EVA_VOICE_LANGUAGE` | Language code | `en` |
| `EVA_DEBUG` | Debug mode | `false` |

See `.env.example` for all available settings.

---

## Architecture

```
eva/
├── core/               # Engine, config, events, plugins
│   ├── config.py       # Pydantic-based configuration
│   ├── engine.py       # Central orchestrator
│   ├── events.py       # Pub/sub event bus
│   └── plugin.py       # Plugin base class & manager
├── voice/              # Speech recognition & TTS
│   ├── recognizer.py   # Speech-to-text
│   ├── synthesizer.py  # Text-to-speech
│   ├── wake_word.py    # Wake-word detection
│   └── plugin.py       # Voice plugin
├── system_control/     # OS interaction
│   ├── app_launcher.py # Launch/close apps
│   ├── file_ops.py     # File operations
│   ├── media.py        # Media playback control
│   └── plugin.py       # System plugin
├── web/                # Online services
│   ├── search.py       # Web search
│   ├── news.py         # RSS news
│   ├── weather.py      # Weather (Open-Meteo)
│   ├── email_client.py # Email via SMTP
│   └── plugin.py       # Web plugin
├── ai_brain/           # LLM integration
│   ├── providers.py    # Gemini, OpenAI, NVIDIA
│   ├── brain.py        # Context & reasoning
│   ├── tools.py        # Tool registry
│   └── plugin.py       # AI brain plugin
├── productivity/       # Document & code tools
│   ├── documents.py    # Word, Excel, PowerPoint, HTML
│   ├── code_assistant.py # Code execution & analysis
│   └── plugin.py       # Productivity plugin
├── plugins/            # External plugin directory
├── utils/              # Helper functions
└── cli.py              # CLI entry point
```

---

## Writing Custom Plugins

Create a new plugin in `~/.eva/plugins/my_plugin/plugin.py`:

```python
from eva.core.plugin import Plugin


class MyPlugin(Plugin):
    name = "my_plugin"
    description = "My custom plugin"
    version = "0.1.0"

    def initialize(self):
        self.events.subscribe("input.received", self.on_input)

    def on_input(self, event):
        text = event.data.get("text", "")
        if "hello plugin" in text.lower():
            print("Hello from my plugin!")

    def get_commands(self):
        return {
            "my command": lambda args: "Plugin response!",
        }


def create_plugin(engine):
    return MyPlugin(engine)
```

EVA will automatically discover and load plugins from the plugins directory.

---

## AI Provider Setup

### Google Gemini (Free Tier)
1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Create an API key
3. `export EVA_AI_GEMINI_API_KEY='your-key'`

### OpenAI
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create an API key
3. `export EVA_AI_OPENAI_API_KEY='your-key'`

### NVIDIA NIM
1. Go to [NVIDIA Build](https://build.nvidia.com/)
2. Get an API key
3. `export EVA_AI_NVIDIA_API_KEY='your-key'`

---

## License

MIT License — see [LICENSE](LICENSE) for details.
