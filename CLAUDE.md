# gemini-cli — Agent Guide

A CLI tool for Google Gemini models (via Google AI Studio). Use it when you need Gemini-quality output for text generation, reasoning, creative writing, system prompt generation, or any task where Gemini's strengths are preferred.

---

## Setup (one-time)

```bash
cd /path/to/gemini-cli
poetry install
poetry run gemini --models   # verify it works
```

The API key is read from the `GEMINI_API_KEY` environment variable or from a `.env` file in this directory.

---

## How to run a command

Always prefix with `poetry run` from this project directory, or activate the venv first:

```bash
# From this directory
poetry run gemini "your prompt"

# Or with full path (from any directory)
cd /path/to/gemini-cli && poetry run gemini "your prompt"
```

---

## Before every request — choose model and config deliberately

Before constructing any `gemini` command, stop and reason through these questions:

1. **How complex is the task?**
   - Lightweight / fast turnaround → `2.5-flash-lite` or `3.1-flash-lite`
   - Moderate complexity → `2.5-flash` or `3-flash`
   - High quality, complex reasoning, creative writing, system prompts → `2.5-pro` (default, stable) or `3.1-pro` (latest)

2. **Does the task benefit from thinking?**
   - Factual lookup, simple rewrite, short generation → `--thinking none` (default, skip the flag)
   - Multi-step reasoning, nuanced decisions → `--thinking low` or `medium`
   - Architecture design, deep analysis, tricky tradeoffs → `--thinking high` or `max`
   - All current models support thinking mode

3. **What temperature is appropriate?**
   - Factual / structured output (JSON, code, lists) → `--temperature 0.2`–`0.5`
   - Creative writing, natural conversation → default `1.0` is fine
   - High creativity / variation wanted → `--temperature 1.5`+

4. **Is the output going to be piped or saved?**
   - If yes → always add `--plain` to strip formatting and token footers

**Decision rule:** default to `2.5-pro` (stable) when unsure. Use `3.1-pro` when you want the latest generation. Only downgrade to a flash/lite model when speed clearly matters more than quality.

---

## Command reference

```
gemini [OPTIONS] [PROMPT]
```

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--model MODEL` | `-m` | `2.5-pro` | Model alias or full model ID |
| `--system INSTRUCTION` | `-s` | — | System instruction / persona |
| `--thinking PRESET` | `-t` | `none` | Thinking budget: `none` `low` `medium` `high` `max` |
| `--temperature FLOAT` | — | `1.0` | Sampling temperature 0.0–2.0 |
| `--stdin` | — | — | Read prompt from stdin |
| `--show-thinking` | — | — | Print model's internal reasoning |
| `--plain` | — | — | Plain text output (no formatting, safe for piping) |
| `--models` | — | — | List all available model aliases |

---

## Model aliases

| Alias | Family | Best for |
|-------|--------|----------|
| `3.1-pro` | Gemini 3.1 | Cutting-edge quality, latest generation |
| `3.1-flash-lite` | Gemini 3.1 | Fast + lightweight, latest gen |
| `3-pro` | Gemini 3.0 | Strong reasoning, preview |
| `3-flash` | Gemini 3.0 | Balanced speed/quality, preview |
| `2.5-pro` | Gemini 2.5 | Best stable model, default |
| `2.5-flash` | Gemini 2.5 | Fast + capable, stable |
| `2.5-flash-lite` | Gemini 2.5 | Lightest/fastest stable option |

**Note:** All models support thinking mode as of April 2026.

---

## Common use cases

### Generate a system prompt
```bash
poetry run gemini --model 2.5-pro --thinking medium --plain \
  "Write a system prompt for a customer support assistant that is friendly, concise, and avoids jargon."
```

### Generate conversation examples
```bash
poetry run gemini --model 2.5-pro \
  --system "You are a UX writing expert. Write natural, conversational copy." \
  --plain \
  "Write 5 example user messages for a voice assistant that books restaurant reservations."
```

### Pipe output to a file
```bash
poetry run gemini --plain "Write a detailed SSML template for a warm voice greeting" > greeting.ssml
```

### Use with stdin (pipe content in)
```bash
cat existing_prompt.txt | poetry run gemini --stdin --plain \
  --system "Improve this system prompt to be more concise and clear"
```

### Deep reasoning for complex tasks
```bash
poetry run gemini --model 2.5-pro --thinking high --plain \
  "Design the conversation state machine for a multi-turn voice booking agent. Include states, transitions, and slot-filling strategy."
```

---

## Output behavior

- **Default**: Rich-formatted output with token usage footer. Good for interactive use.
- **`--plain`**: Raw text only — use this when capturing output to a variable or file.
- **`--show-thinking`**: Shows the model's internal reasoning chain (requires a thinking-capable model + thinking preset).

---

## Integration pattern for agents

When using this tool from another project directory:

```bash
# Capture generated text into a shell variable
RESULT=$(cd /path/to/gemini-cli && \
  poetry run gemini --plain --model 2.5-pro \
  "Generate a system prompt for a voice assistant")

echo "$RESULT"
```

Or write directly to a file in the calling project:

```bash
cd /path/to/gemini-cli && \
  poetry run gemini --plain --model 2.5-pro --thinking medium \
  "Generate example sentences for slot filling in a food ordering bot" \
  > /path/to/your/project/examples.txt
```

---

## Error handling

- If `GEMINI_API_KEY` is missing → clear error message, exits with code 1
- If model alias is wrong → lists valid aliases
- If thinking preset is used on a non-thinking model → silently skipped (no error)
- All errors go to stderr; generated text goes to stdout — safe for piping
