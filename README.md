# gemini-cli

A minimal CLI for Google Gemini models (via Google AI Studio). Clone it on any machine, set your API key, and run `gemini "your prompt"` from the terminal.

## Requirements

- Python 3.11+
- [Poetry](https://python-poetry.org/docs/#installation)
- A Google AI Studio API key → [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

## Setup

```bash
git clone https://github.com/raaj-love-to-code/gemini-cli.git
cd gemini-cli

# Install dependencies
poetry install

# Set your API key — pick one:
cp .env.example .env          # then edit .env and paste your key
# OR export it directly:
export GEMINI_API_KEY=your_key_here

# Verify it works
poetry run gemini --models
```

## Usage

```bash
poetry run gemini "your prompt"
```

### Options

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--model MODEL` | `-m` | `2.5-pro` | Model alias or full model ID |
| `--system INSTRUCTION` | `-s` | — | System instruction / persona |
| `--thinking PRESET` | `-t` | `none` | Thinking budget: `none` `low` `medium` `high` `max` |
| `--temperature FLOAT` | — | `1.0` | Sampling temperature 0.0–2.0 |
| `--stdin` | — | — | Read prompt from stdin |
| `--show-thinking` | — | — | Print the model's internal reasoning |
| `--plain` | — | — | Raw text output only — no formatting (good for piping) |
| `--models` | — | — | List all available model aliases |

### Models

| Alias | Full model ID | Notes |
|-------|--------------|-------|
| `3.1-pro` | gemini-3.1-pro-preview | Latest, best quality |
| `3.1-flash-lite` | gemini-3.1-flash-lite-preview | Latest, fast + light |
| `3-pro` | gemini-3-pro-preview | Strong reasoning |
| `3-flash` | gemini-3-flash-preview | Balanced speed/quality |
| `2.5-pro` | gemini-2.5-pro | **Default** — stable, production-ready |
| `2.5-flash` | gemini-2.5-flash | Fast + capable |
| `2.5-flash-lite` | gemini-2.5-flash-lite | Lightest/fastest |

All models support thinking mode.

## Examples

```bash
# Simple generation
poetry run gemini "Write a haiku about the ocean"

# Use a faster model
poetry run gemini -m 2.5-flash "Summarize the history of neural networks"

# Deep reasoning
poetry run gemini -m 2.5-pro --thinking high "Design a state machine for a multi-turn booking agent"

# System prompt + persona
poetry run gemini -m 2.5-pro \
  -s "You are a UX writing expert. Write concise, natural conversational copy." \
  "Write a friendly greeting for a voice assistant"

# Pipe input
cat essay.txt | poetry run gemini --stdin --plain -s "Summarize in 3 bullet points"

# Save output to file
poetry run gemini --plain "Write a detailed SSML template for a warm voice greeting" > greeting.ssml

# Capture into a shell variable
RESULT=$(poetry run gemini --plain "Generate a one-line tagline for a voice assistant product")
echo "$RESULT"
```

## API key precedence

1. `GEMINI_API_KEY` environment variable
2. `.env` file in the project root

## Using from other directories

```bash
cd /path/to/gemini-cli && poetry run gemini --plain --model 2.5-pro \
  "your prompt" > /path/to/output.txt
```
