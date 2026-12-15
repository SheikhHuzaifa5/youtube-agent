from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import requests
import streamlit as st

ROOT = Path(__file__).parent
CONFIG_PATH = ROOT / "config" / "channel.json"
RENDERS = ROOT / "renders"
RENDERS.mkdir(exist_ok=True)

DEFAULT_CONFIG = {
    "channel": {
        "name": "Flow with Huzaifa",
        "primary_language": "English",
        "niche": "AI automation, AI agents, no-code workflows, and practical AI projects",
    },
    "content_pillars": [
        "AI agents", "AI automation", "No-code workflows",
        "Practical AI projects", "Free AI tools", "Workflow integrations",
    ],
}

st.set_page_config(page_title="Flow with Huzaifa | YouTube Agent", page_icon="🎬", layout="wide")


def load_config() -> dict:
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            st.warning("Channel config could not be read. Using safe defaults.")
    return DEFAULT_CONFIG


CONFIG = load_config()
CHANNEL = CONFIG.get("channel", DEFAULT_CONFIG["channel"])
PILLARS = CONFIG.get("content_pillars", DEFAULT_CONFIG["content_pillars"])


def ffmpeg_path() -> str | None:
    return shutil.which("ffmpeg")


def ffprobe_duration(media_path: Path) -> float | None:
    probe = shutil.which("ffprobe")
    if not probe:
        return None
    result = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        return None
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def web_research(query: str, limit: int = 8) -> list[dict[str, str]]:
    from ddgs import DDGS
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=limit))
    return [
        {
            "title": str(item.get("title", "Untitled")),
            "url": str(item.get("href", "")),
            "snippet": str(item.get("body", "")),
        }
        for item in results
    ]


def ollama_generate(prompt: str, model: str, base_url: str) -> str:
    response = requests.post(
        base_url.rstrip("/") + "/api/generate",
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=300,
    )
    response.raise_for_status()
    answer = response.json().get("response", "").strip()
    if not answer:
        raise RuntimeError("The local model returned an empty response.")
    return answer


def script_prompt(topic: str, video_format: str, duration: int, style: str,
                  sources: list[dict[str, str]]) -> str:
    source_notes = "\n".join(
        f"- {s['title']}\n  URL: {s['url']}\n  Notes: {s['snippet']}"
        for s in sources
    ) or "No research results were supplied. State uncertainty and do not invent sources."
    if video_format == "YouTube Shorts":
        format_notes = (
            f"Target duration: about {duration} seconds. Vertical 9:16. "
            "One focused idea, strong first-line hook, quick explanation, useful payoff, "
            "and a natural closing. Keep spoken language concise."
        )
    else:
        format_notes = (
            f"Target duration: about {duration} minutes. Landscape 16:9. "
            "Use a strong opening, clear sections, practical step-by-step teaching, "
            "examples, transitions, recap, and closing."
        )
    pillars = ", ".join(PILLARS)
    return f"""
You are the dedicated YouTube researcher and scriptwriter for {CHANNEL.get('name', 'Flow with Huzaifa')}.
The channel's primary language is English. Its niche is: {CHANNEL.get('niche', DEFAULT_CONFIG['channel']['niche'])}.
Allowed content pillars: {pillars}.

STRICT NICHE RULE:
First decide whether the topic directly fits the channel niche and at least one allowed content pillar.
If it does not fit, do not write a video. Return exactly:
OUT_OF_NICHE: This topic does not fit the Flow with Huzaifa channel.
Then briefly explain which channel topics are suitable instead.

Topic: {topic}
Format: {video_format}
Style: {style}
{format_notes}

If the topic is in-niche, create original English content and return:
1. Three clickable but accurate title options.
2. A concise video promise.
3. Full voice-over script. Add [VISUAL: ...] cues where useful.
4. Suggested chapters for long videos, or beat-by-beat timing for Shorts.
5. A fact-check checklist identifying claims that need manual verification.
6. YouTube description with relevant source URLs.
7. 8-12 relevant tags.
8. Thumbnail concept with short readable text.

Research notes are leads, not guaranteed facts. Never invent statistics, quotes, dates,
tool features, prices, or citations. Distinguish open-source, genuinely free, free-tier,
and paid tools. Mention uncertainty. Use only the supplied source URLs; do not fabricate links.

Research notes:
{source_notes}
""".strip()


def spoken_text(script: str) -> str:
    text = re.sub(r"\[VISUAL:.*?\]", " ", script, flags=re.IGNORECASE)
    text = re.sub(r"^\s*#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*(OUT_OF_NICHE:.*)$", "", text, flags=re.MULTILINE)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def create_voiceover(text: str, output: Path, rate: int) -> bool:
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    engine.save_to_file(text, str(output))
    engine.runAndWait()
    engine.stop()
    return output.exists() and output.stat().st_size > 1000


def timestamp(seconds: float) -> str:
    total_ms = max(0, int(seconds * 1000))
    hours, total_ms = divmod(total_ms, 3_600_000)
    minutes, total_ms = divmod(total_ms, 60_000)
    secs, millis = divmod(total_ms, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def make_draft_srt(text: str, duration: float, output: Path) -> None:
    words = spoken_text(text).split()
    chunks = [" ".join(words[i:i + 7]) for i in range(0, len(words), 7)]
    if not chunks:
        output.write_text("", encoding="utf-8")
        return
    seconds_per_chunk = duration / len(chunks)
    rows = []
    for index, chunk in enumerate(chunks):
        start = index * seconds_per_chunk
        end = min((index + 1) * seconds_per_chunk, duration)
        rows.extend([
            str(index + 1),
            f"{timestamp(start)} --> {timestamp(end)}",
            chunk,
            "",
        ])
    output.write_text("\n".join(rows), encoding="utf-8")


def render_slideshow(images: list[Path], audio: Path, output: Path, ratio: str) -> bool:
    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed or is missing from PATH.")
    if not images:
        raise RuntimeError("Upload at least one JPG, PNG, or WEBP visual.")
    duration = ffprobe_duration(audio)
    if not duration or duration <= 0:
        raise RuntimeError("Could not read voice-over duration. Install FFprobe with FFmpeg.")
    width, height = (1080, 1920) if ratio == "9:16" else (1920, 1080)
    seconds_each = max(duration / len(images), 1.0)

    with tempfile.TemporaryDirectory() as temp_dir:
        listing = Path(temp_dir) / "slides.txt"
        lines = []
        for image_path in images:
            safe = str(image_path.resolve()).replace("'", "'\\''")
            lines.append(f"file '{safe}'")
            lines.append(f"duration {seconds_each:.4f}")
        last = str(images[-1].resolve()).replace("'", "'\\''")
        lines.append(f"file '{last}'")
        listing.write_text("\n".join(lines), encoding="utf-8")

        command = [
            ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
            "-i", str(audio),
            "-vf",
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},format=yuv420p",
            "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", str(output),
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(result.stderr[-2500:])
    return output.exists() and output.stat().st_size > 1000


st.title("🎬 Flow with Huzaifa — YouTube Agent")
st.caption("English-first AI automation channel | Long-form videos + Shorts")
with st.sidebar:
    st.subheader("Channel profile")
    st.write(f"**{CHANNEL.get('name', 'Flow with Huzaifa')}**")
    st.write(f"Language: **{CHANNEL.get('primary_language', 'English')}**")
    st.write("**Niche pillars**")
    for pillar in PILLARS:
        st.markdown(f"- {pillar}")
    st.divider()
    st.subheader("Local AI")
    ollama_url = st.text_input("Ollama server", "http://localhost:11434")
    model = st.text_input("Ollama model", "llama3.2:3b")
    st.write("FFmpeg:", "✅ Found" if ffmpeg_path() else "❌ Not found")
    try:
        check = requests.get(ollama_url.rstrip("/") + "/api/tags", timeout=2)
        st.write("Ollama:", "✅ Connected" if check.ok else "❌ Not ready")
    except requests.RequestException:
        st.write("Ollama: ❌ Not connected")

research_tab, production_tab, guide_tab = st.tabs(
    ["1 · Research & Script", "2 · Voice & Video", "3 · Setup Guide"]
)

with research_tab:
    col_a, col_b = st.columns([1, 1])
    with col_a:
        video_format = st.radio("Video format", ["YouTube Shorts", "Long-form video"])
        topic = st.text_input("Video topic", placeholder="Build an AI research assistant with free tools")
        style = st.selectbox(
            "Presentation style",
            ["Step-by-step tutorial", "Faceless explainer", "Practical project", "Tool comparison", "Case study"],
        )
        duration = st.slider(
            "Target duration (seconds)" if video_format == "YouTube Shorts" else "Target duration (minutes)",
            20 if video_format == "YouTube Shorts" else 3,
            60 if video_format == "YouTube Shorts" else 25,
            40 if video_format == "YouTube Shorts" else 8,
        )
    with col_b:
        st.subheader("Research")
        query = st.text_input("Research search", value=topic, key="research_query")
        if st.button("🔎 Research topic", disabled=not query.strip()):
            try:
                with st.spinner("Searching for relevant sources..."):
                    st.session_state["research_sources"] = web_research(query)
            except Exception as exc:
                st.error(f"Research failed: {exc}")
        sources = st.session_state.get("research_sources", [])
        if sources:
            for source in sources:
                st.markdown(f"**[{source['title']}]({source['url']})**")
                st.caption(source["snippet"])
        else:
            st.info("Search for the topic to collect source links and research notes.")

    if st.button("✨ Generate English script", type="primary", disabled=not topic.strip()):
        try:
            sources = st.session_state.get("research_sources", [])
            prompt = script_prompt(topic, video_format, duration, style, sources)
            with st.spinner("The local Ollama model is preparing your draft..."):
                generated = ollama_generate(prompt, model, ollama_url)
            st.session_state["script_draft"] = generated
            st.session_state["draft_format"] = video_format
            st.success("Draft generated. Review the sources, facts, and script before production.")
        except requests.ConnectionError:
            st.error("Cannot connect to Ollama. Start Ollama and check the model name.")
        except requests.HTTPError as exc:
            st.error(f"Ollama returned an error: {exc}")
        except Exception as exc:
            st.error(f"Generation failed: {exc}")

    if "script_draft" in st.session_state:
        st.subheader("Review and edit")
        st.session_state["script_draft"] = st.text_area(
            "Editable English script", st.session_state["script_draft"], height=430
        )
        st.download_button(
            "⬇️ Download script",
            st.session_state["script_draft"],
            file_name="flow_with_huzaifa_script.txt",
            mime="text/plain",
        )
        if st.session_state["script_draft"].startswith("OUT_OF_NICHE:"):
            st.warning("This topic was flagged as outside the channel niche. Do not produce it.")

with production_tab:
    st.subheader("Create narration and assemble a video draft")
    default_script = spoken_text(st.session_state.get("script_draft", ""))
    voice_script = st.text_area("Voice-over text (English)", value=default_script, height=230)
    speed = st.slider("Voice speed", 120, 210, 165)
    ratio = st.radio("Output aspect ratio", ["9:16 (Shorts)", "16:9 (Long-form)"], horizontal=True)
    uploaded = st.file_uploader(
        "Upload your own or properly licensed visuals",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
    )
    if st.button("🎙️ Generate offline voice-over", disabled=not voice_script.strip()):
        try:
            audio_file = RENDERS / "voiceover.wav"
            with st.spinner("Generating narration with an installed system voice..."):
                success = create_voiceover(voice_script, audio_file, speed)
            if success:
                st.session_state["voiceover_path"] = str(audio_file)
                st.audio(audio_file.read_bytes(), format="audio/wav")
                st.success("Voice-over is ready.")
            else:
                st.error("Voice-over file was not created. Check installed system voices.")
        except Exception as exc:
            st.error(f"Voice-over failed: {exc}")

    if st.button("🎞️ Render MP4 draft", type="primary", disabled=not voice_script.strip() or not uploaded):
        audio_path = Path(st.session_state.get("voiceover_path", ""))
        if not audio_path.is_file():
            st.error("Generate the voice-over first.")
        else:
            try:
                images = []
                for index, file in enumerate(uploaded):
                    suffix = Path(file.name).suffix.lower()
                    image_path = RENDERS / f"visual_{index}{suffix}"
                    image_path.write_bytes(file.getvalue())
                    images.append(image_path)
                is_short = ratio.startswith("9:16")
                output = RENDERS / ("flow_short.mp4" if is_short else "flow_long_video.mp4")
                with st.spinner("FFmpeg is rendering your video draft..."):
                    render_slideshow(images, audio_path, output, "9:16" if is_short else "16:9")
                st.video(output.read_bytes())
                st.download_button(
                    "⬇️ Download MP4",
                    output.read_bytes(),
                    file_name=output.name,
                    mime="video/mp4",
                )
                duration_seconds = ffprobe_duration(audio_path) or 1
                srt_file = RENDERS / "captions_draft.srt"
                make_draft_srt(voice_script, duration_seconds, srt_file)
                st.download_button(
                    "Download draft subtitles (.srt)",
                    srt_file.read_text(encoding="utf-8"),
                    file_name="captions_draft.srt",
                    mime="application/x-subrip",
                )
            except Exception as exc:
                st.error(f"Render failed: {exc}")

with guide_tab:
    st.subheader("Windows quick start")
    st.markdown("Install Python 3.10+, FFmpeg, and Ollama. Then open PowerShell in the repository folder.")
    st.code(
        "python -m venv .venv\n"
        ".venv\\Scripts\\activate\n"
        "pip install -r requirements.txt\n"
        "ollama pull llama3.2:3b\n"
        "streamlit run app.py",
        language="powershell",
    )
    st.markdown(
        "- Keep Ollama running while generating scripts.\n"
        "- FFmpeg and FFprobe must be available on PATH.\n"
        "- Offline narration uses voices installed on your operating system.\n"
        "- Upload images you own or are licensed to use.\n"
        "- Research snippets are not proof: open and verify original sources.\n"
        "- Subtitle timing in this first build is approximate, not word-level speech alignment."
    )
    st.warning(
        "This first MVP creates slideshow-style video drafts from your images and narration. "
        "Automatic cinematic video generation, accurate speech-aligned captions, thumbnail design, "
        "and direct YouTube publishing are future development stages."
    )
