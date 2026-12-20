# Clashi local assistant

Open-source local chat assistant. It talks only to Ollama on this computer, stores recent turns in a local SQLite file, and can speak replies with a local Piper install.

## What it does

- Sends chat messages to a local Ollama model.
- Keeps the latest conversation turns in `data/memory.sqlite3`.
- Optionally writes a WAV file with Piper.
- Reads model name, ports, and paths from `.env` or the process environment.

It does not call cloud APIs, and it refuses any Ollama host other than `127.0.0.1`, `localhost`, or `::1`.

## Requirements

- Python 3.11 or newer
- [Ollama](https://ollama.com) running locally
- A pulled model, for example `qwen3:30b-local` or `qwen3:8b`
- Optional: [Piper](https://github.com/OHF-Voice/piper1-gpl) and one Arabic voice file

`requirements.txt` lists no third-party Python packages. The code uses the standard library only.

## Setup

```bash
cp .env.example .env
```

Edit `.env`:

- `OLLAMA_MODEL` — model name already pulled in Ollama
- `OLLAMA_PORT` — default `11434`
- `PIPER_BIN` and `PIPER_VOICE` — leave empty to skip speech

`.env` is ignored by git.

## Run

```bash
python main.py --check
python main.py --once "ما عاصمة قطر؟"
python main.py --speak --once "Say hello in one short sentence."
python main.py
```

Inside the chat:

- `/clear` deletes saved turns
- `/exit` quits

## Files

| File | Role |
| --- | --- |
| `config.py` | Loads `.env` and validates local settings |
| `llm.py` | Calls the local Ollama chat API |
| `tts.py` | Runs the local Piper binary |
| `memory.py` | Saves recent turns in SQLite |
| `main.py` | Command-line loop |

## License

MIT. See `LICENSE`.
