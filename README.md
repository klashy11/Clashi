# Clashi local assistant

Open-source local chat assistant. It talks only to Ollama on this computer, stores recent turns in a local SQLite file, and can speak replies with a local Piper install.

## What it does

- Sends chat messages to a local Ollama model.
- Keeps the latest conversation turns in `data/memory.sqlite3`.
- Optionally writes a WAV file with Piper.
- Searches public DuckDuckGo instant answers, then Wikipedia if needed. This is not a full browser search.
- Lists and reads files inside approved folders, and reads Discord channels the bot token can already see.
- Runs a script from `scripts/` only after you type `yes`.
- Reads model name, ports, and paths from `.env` or the process environment.

It refuses any Ollama or Open WebUI host other than `127.0.0.1`, `localhost`, or `::1`. Web search and Discord are the only outbound lookups, and Discord stays off until `DISCORD_BOT_TOKEN` is set.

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

- `/search words` searches the public web
- `/files` lists an approved folder
- `/read path` reads one text file from an approved folder
- `/discord` lists servers the bot can read
- `/scripts` lists approved scripts
- `/run show-time.py` asks for approval, then runs that script
- `/clear` deletes saved turns
- `/exit` quits

To connect the same tools to Open WebUI, sign in as the admin and set `OPENWEBUI_EMAIL` and `OPENWEBUI_PASSWORD` in the environment, then run `python register_openwebui.py`. The script does not reset the password.

## Files

| File | Role |
| --- | --- |
| `config.py` | Loads `.env` and validates local settings |
| `llm.py` | Calls the local Ollama chat API |
| `tts.py` | Runs the local Piper binary |
| `memory.py` | Saves recent turns in SQLite |
| `main.py` | Command-line loop |
| `search.py` | Public web search |
| `files.py` | Approved-folder file listing and reading |
| `discord_read.py` | Read-only Discord access |
| `scripts.py` | Approved script runner |
| `openwebui_tool.py` | Open WebUI tool file |
| `register_openwebui.py` | Registers that tool after admin login |

## License

MIT. See `LICENSE`.
