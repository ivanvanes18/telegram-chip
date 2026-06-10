# Human20 direct Telegram research scrape notes

Session pattern from scraping `ЧЕЛОВЕК 2.0: воркшоп` directly with `telegram-chip` / Telethon to compare against Human20 API/MCP export.

## When to use

Use this when Ivan asks to inspect the actual Telegram workshop/group rather than the portal/API export, especially to find GitHub links, skills, plugins, archives, or research-related posts.

## Proven direct-scrape shape

1. Use the Hermes copy of telegram-chip:
   - `~/.hermes/skills/openclaw-imports/telegram-chip/`
   - Python: `.venv/bin/python`
2. Check whether the local API server is running. If it is running and a long direct Telethon export is needed, stop it intentionally first, then restart and verify `/health` afterwards.
3. Resolve dialogs with `iter_dialogs()` and match the forum title. In the Human20 case the target was:
   - title: `ЧЕЛОВЕК 2.0: воркшоп`
   - chat id: `-1003598068116`
   - private review links: `https://t.me/c/3598068116/<message_id>`
4. Fetch forum topics with `functions.messages.GetForumTopicsRequest(peer=...)` and map messages to topics using `reply_to.reply_to_top_id` or `reply_to.reply_to_msg_id`.
5. Iterate full history with `client.iter_messages(entity, limit=None)`.
6. Extract URLs from all of:
   - raw text regex;
   - `MessageEntityTextUrl`;
   - `MessageEntityUrl` offsets;
   - inline button URLs in `msg.reply_markup`.
7. Normalize GitHub repo URLs to `https://github.com/<owner>/<repo>` for dedupe, but keep the original URL list in the raw CSV.
8. Produce both raw and curated artifacts under `~/.hermes/media_cache/<task>/`:
   - `all_github_links.csv` — every message containing GitHub links;
   - `research_github_candidates.csv` — broad keyword-filtered research/skill candidates;
   - `prompt_injection_hits.csv` — prompt-injection / invisible Unicode / SkillSpector hits;
   - `curated-research-links.md` — human-readable shortlist with Telegram review links.

## Useful research keyword buckets

- deep/web research: `deep-research`, `deep research`, `OpenSeeker`, `AutoResearch`, `Parallel.ai`, `research`, `ресерч`, `рисеч`, `исслед`.
- search/retrieval/docs: `perplex`, `perplexity`, `sonar`, `getdocs`, `qmd`, `LightRAG`, `RAG`, `documentation`, `docs`, `obsidian`, `memory`, `wiki`.
- OSINT/external-source collection: `osint`, `maigret`, `Agent-Reach`, `username`.
- browser/API/data extraction: `browser-to-api`, `CDP`, `scraper`, `crawler`, `парс`, `youtube`, `transcript`.
- monitoring/digests: `digest`, `monitor`, `radar`, `watchlist`, `news`, `дайджест`, `монитор`, `радар`.
- prompt injection/security: `prompt injection`, `inject`, `hidden instruction`, `SkillSpector`, `U+200B`, `невидим`, `unicode`, `инъекц`, `инжект`.

## Human20 direct-vs-API lesson

Direct Telegram and Human20 API/MCP export are not equivalent:

- Direct Telegram sees current full forum history, current message IDs, topics, private `t.me/c` links, message entities, and inline buttons.
- API/MCP export may expose fewer messages, transformed/export IDs, and less Telegram-specific metadata.
- In final reports, explicitly label which source was used. If both were used, present direct Telegram as ground truth for current group links and API export as a portal/catalog comparison layer.

## Safety notes

- Do not print or save `.env` secrets, session strings, API IDs/hashes, phone codes, 2FA passwords, or auth cookies.
- For OSINT tools such as Maigret or Claude-OSINT, label safe/ethical boundaries before recommending operational use.
- For browser/API reverse engineering, warn about auth/session traffic and avoid storing private request payloads.
