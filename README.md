# Flow with Huzaifa — YouTube Agent

## Browser edition (recommended; no installation)

Open `index.html` in Chrome or Edge. Download the updated repository ZIP or use the **Download raw file** button on GitHub, then open the saved HTML file in your browser. No Python, Node.js, Ollama, FFmpeg or paid API account is required.

For a hosted browser link, enable GitHub Pages under **Settings → Pages → Deploy from a branch → main → /(root)**. The public site will be available after GitHub completes deployment. Publishing is optional: the downloaded file also runs in a browser.


### v1.4: Optional Uplika YouTube publishing and research

The new **Uplika** section connects directly to the documented [Uplika REST API](https://uplika.com/en/docs) when the local browser allows cross-origin requests. It is independent of the ChatGPT Uplika OAuth connection.

1. In the Uplika dashboard, connect your own YouTube channel and create a scoped REST API key (read & write for publishing). Confirm your account is on the free option; check [current quotas and pricing](https://uplika.com/en#pricing). Never enable paid billing just to use this workflow.
2. Open the downloaded Flow Studio HTML in Chrome or Edge, enter the Uplika key in the Uplika panel, confirm free-tier consent, and click **Find my YouTube channel**. Select the intended channel.
3. **Research current topic** reads public videos for an on-niche project keyword. **Read recent channel videos** requests your channel’s recent posts/available basic counts. Research results are for inspiration, not verified technical facts or a guaranteed trend ranking. Deep YouTube Analytics (watch time/impressions) is unavailable. Public research has separate quotas.
4. Use **Optimize English title & SEO** in the Publishing package to draft searchable metadata from the current English storyboard using the existing eligible Gemini free-tier key. Review descriptions, tags and source links.
5. Render your video or choose a previously exported file. Select **Save draft in Uplika** (default, no YouTube publishing), **Upload as private on YouTube**, or **Schedule public YouTube upload** with a specific local date/time. Review the destination, title and video, check the approval box, and confirm the final dialog. The app marks the uploaded video as AI-generated. Check the returned post ID and status; a submission is not proof of publication.
6. The key remains only in the current local page; clear it after use. The API receives only approved video/metadata and explicitly requested read/search data. Media is uploaded using a signed storage URL without transmitting the API key to storage. Do not share keys or commit them.
7. If the REST API or storage does not allow browser cross-origin requests, a quota is reached, or an operation fails, download the video and copy metadata and finish in the Uplika dashboard. No paid upgrade or background posting is triggered.

All Uplika requests, including AI SEO, consent, draft/schedule/private body, signed upload, duplicate protection, quota errors and key non-persistence, were tested with mocked responses. Live authentication, actual API response compatibility, cross-origin requests and a real upload still require an eligible user's browser and key. No upload has been performed during development.

### v1.3: AI classroom video production

The Production preview includes three original, browser-rendered visual styles:

- **AI Teacher · cinematic virtual classroom:** an embedded AI-generated presenter photograph with camera motion, lighting, and an animated lesson board. This is a photo-based virtual presenter, not a photoreal lip-synced talking head.
- **Animated teacher · classroom explainer:** an illustrated presenter with blinking, gestures and audio-reactive mouth animation (not phoneme-level lip sync).
- **Motion graphics only:** animated workflow nodes, comparisons, steps and key points without a presenter.

AI scripts now include scene-specific board types and editable visual labels; existing drafts can use generated defaults. Click **Play motion preview** before rendering. Scene transitions, animated captions, and the chosen visuals are included in both vertical Shorts and landscape long videos. The classroom image is embedded in the HTML, so there is no separate image download, new API, or paid service for video visuals.

### v1.2: Online AI for slower computers

The downloaded HTML now includes optional **Gemini 3.5 Flash-Lite** script generation and **Gemini 3.8 Flash-Lite TTS** narration. Create your own key in [Google AI Studio](https://aistudio.google.com/api-keys), use only an eligible free-tier project without paid billing, enter the key into the local app, and select Online AI. Google may use free-tier prompts to improve products; do not include sensitive information. The key is sent directly to Google's API and is not stored in the project or draft. The free tier is subject to account eligibility, rate limits and model availability; the app cannot verify billing status. For manual fallback, paste an English script into the import panel, or use Instant free draft. Local AI uses a cancellable background worker, but worker initialization and large model downloads may still fail in some browsers. The online endpoints and import logic passed mock-based tests; live inference needs the user's eligible API key to test.

### Free browser workflow

1. Select Shorts (9:16) or Long (16:9) and enter an on-niche topic in English.
2. Search public GitHub projects and open the linked official documentation; add reviewed facts and source URLs. If search is rate limited, use manual research notes.
3. Generate an editable storyboard. The instant draft is template-based, not generative AI. Optional on-device browser AI or SmolLM2 runs without per-request fees, but requires supported hardware and initial model downloads; review and expand the output.
4. Review the script. Use Kokoro to generate English narration (model downloaded from Hugging Face, processed locally), or upload your own WAV/MP3/OGG audio. The browser speech preview is not exportable.
5. Add optional owned/licensed tutorial screenshots and review image permissions. Select a visual style, review the editable board labels, and play the motion preview. Original animated graphics and chunk-based captions are built in.
6. Render with the browser's MediaRecorder (MP4 where supported, otherwise WebM). Keep the tab visible. Rendering takes roughly the narration duration. Download the video, WAV, SRT, thumbnail and publishing metadata.
7. Review and upload manually, or explicitly approve an optional Uplika draft, private upload or scheduled public post. Nothing publishes merely because a video was rendered.

### Constraints

- Internet access is needed for live research and first-time model/runtime downloads. GitHub unauthenticated request limits, CDN availability, browser support, device memory, and CPU speed can still affect operation. For weak hardware use instant draft and uploaded audio.
- The local AI model download is approximately 400 MB plus runtime; Kokoro q8 also requires a model download. No paid API is mandatory; neither unlimited external service availability nor exact video duration is guaranteed.
- Research is repository descriptions and reference links, not automatic full-page web verification or trend analysis. Approximate captions are not word-aligned ASR. Script templates and small models require editorial review; animations use generated still imagery and motion graphics, not fully generated live-action AI footage.
- Uploaded assets and rendered media stay in the browser unless the user explicitly sends a selected video to Uplika. Only draft text is stored in local browser storage (where supported). Model files use browser caches where available. Do not paste credentials into scripts or research notes.
- The original Python edition remains intact below.

### Browser implementation checks

JavaScript syntax and mock-based checks passed for the niche filter, source collection, both storyboard formats, metadata, canvas dimensions, AI JSON parser and SRT timestamps. Additional canvas-frame tests passed for the photo classroom in both orientations, animated teacher, graphics-only style and scene transitions. Actual external model download, narration inference and browser video recording still require a live Chrome/Edge test.

---

## Original Python edition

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
