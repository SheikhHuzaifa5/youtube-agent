# Flow with Huzaifa — YouTube Agent

An English-first, local-first YouTube production assistant for this channel's niche:

- AI agents
- AI automation
- No-code workflows
- Practical AI projects
- Free AI tools
- Workflow integrations

It supports **YouTube Shorts (9:16)** and **long-form videos (16:9)**.

## MVP features

1. Topic research using the `ddgs` search package (no paid search API key).
2. English script drafting through a local Ollama model.
3. Channel-niche guardrails in the script prompt.
4. Offline voice-over using installed system voices through `pyttsx3`.
5. Slideshow-style MP4 rendering from images you upload, using FFmpeg.
6. Draft SRT subtitles with approximate timing.
7. Downloadable script, MP4, and subtitle files.

This is an initial MVP, not a fully autonomous video studio. It does not yet generate cinematic footage, guarantee word-level subtitle sync, create thumbnails, or publish directly to YouTube.

## Requirements

- Windows, macOS, or Linux
- Python 3.10+
- FFmpeg (including FFprobe) installed and available on PATH
- Ollama installed and running locally

Download a small model, for example:

```bash
ollama pull llama3.2:3b
```

## Windows setup

Open PowerShell in the repository folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Or run `launch.bat` after installing Python, FFmpeg, and Ollama.

## Workflow

1. Choose Shorts or long-form.
2. Enter a topic that fits Flow with Huzaifa.
3. Research the topic and inspect the source links.
4. Generate an English script with Ollama.
5. Review facts and edit the script.
6. Create offline narration.
7. Upload your own or licensed images.
8. Render and download the MP4 draft and approximate SRT captions.

## Important limitations and safety

- Search snippets are research leads, not verified facts. Open primary sources before publishing.
- Verify current tool pricing and free-tier limits.
- Use only media you own or have permission/a suitable license to use.
- Review every script, source, narration, and export before publishing.
- No automatic publishing is enabled.
- Subtitle timing is estimated; use a speech-alignment tool in a later version for accurate captions.

## Project layout

- `app.py` — Streamlit application
- `config/channel.json` — channel identity, language, niche and content guardrails
- `requirements.txt` — Python dependencies
- `launch.bat` — Windows launcher

Version 0.1 — first usable MVP.
