# YouTube Agent

**Flow with Huzaifa** — a channel-focused agent for YouTube Shorts and long-form videos.

## Channel configuration

The agent's content identity and restrictions are defined in [config/channel.json](config/channel.json).

- Primary language: **English**
- Niche: **AI automation, AI agents, no-code workflows, and practical AI projects**
- Shorts: quick tips, tool demonstrations, automation tricks, and concise tutorials (9:16).
- Long-form: detailed step-by-step tutorials, complete projects, and in-depth workflow explanations (16:9).

The agent should reject topics unrelated to the channel niche. It should verify sources, distinguish genuinely free/open-source tools from paid or limited free tiers, and require human review before publishing.

## Content pillars

1. AI agents
2. AI automation
3. No-code workflows
4. Practical AI projects
5. Free AI tools
6. Workflow integrations

## Production formats

Both Shorts and long-form videos use English by default. Research, scripts, voice-over, visuals, subtitles, metadata, and thumbnails should all stay aligned with the channel identity.

## Safety and quality rules

- Prefer official documentation, primary sources, and original repositories.
- Never invent facts, statistics, citations, features, or pricing.
- Check current free-plan limits before describing a tool as free.
- Use only original, licensed, or permission-cleared media.
- Require script and source review before publication.
- Automatic publishing is disabled by default.
