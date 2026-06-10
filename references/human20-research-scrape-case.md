# Human20 workshop research-skill scrape case

Use this as a concrete pattern when Ivan asks to compare Human20 API/catalog results with the live Telegram group.

## Source distinction

- Human20 API/MCP export is a compact index and may expose fewer messages with export-specific IDs.
- Direct Telegram/Telethon scrape is the ground truth for current forum history, topic mapping, entity/button URLs, attachments, and private-group review links.
- Do not claim "I checked Telegram" when only `get_workshop_chat_json` or a portal catalog was used. Say "API/MCP export" until a direct Telethon pass is done.

## Direct scrape pattern used successfully

1. Resolve target forum by dialogs. For this case: `ЧЕЛОВЕК 2.0: воркшоп`, supergroup/forum `-1003598068116`.
2. Fetch forum topics with `functions.messages.GetForumTopicsRequest(peer=...)`.
3. Iterate all messages with `client.iter_messages(entity, limit=None)`.
4. Extract URLs from raw text, `MessageEntityUrl`, `MessageEntityTextUrl`, and inline buttons/reply markup.
5. Normalize GitHub repo links to `https://github.com/<owner>/<repo>` when possible.
6. Preserve date, message id, topic id/title, raw URLs, normalized GitHub repos, snippet, and private review link `https://t.me/c/<internal_id>/<message_id>`.
7. Produce raw CSVs plus a curated Markdown verdict.

## Research keyword buckets

- deep/web research: `deep research`, `deep-research`, `research`, `ресерч`, `исслед`, `OpenSeeker`, `AutoResearch`.
- search/retrieval/docs: `perplex`, `perplexity`, `sonar`, `getdocs`, `qmd`, `LightRAG`, `RAG`, `docs`, `documentation`, `Obsidian`, `memory`.
- OSINT/social sources: `osint`, `Maigret`, `username`, `Twitter`, `Reddit`, `YouTube`, `GitHub`, `Bilibili`.
- scraping/browser/API: `browser-to-api`, `CDP`, `scraper`, `crawler`, `парс`, `api`, `relay`.
- monitoring/digest: `digest`, `дайджест`, `watchlist`, `monitor`, `radar`, `news`.
- prompt-injection/security: `prompt injection`, `hidden instruction`, `SkillSpector`, `U+200B`, `invisible unicode`, `инъекц`, `инжект`.

## Curated verdict pattern

For each repo/tool, separate what it does, class, install/use risk, and whether to TAKE, MERGE PATTERN, KEEP REFERENCE, or SKIP.

For Ivan, avoid "install everything". Prefer class-level adoption:

- docs ingestion: getdocs + QMD pattern;
- research quality: multi-model triangulation + primary-source verification from deep-research;
- orchestration: parallel-orchestrator method around `delegate_task`;
- security: SkillSpector-style hidden instruction/prompt-injection checks;
- domain-specific packs only when the domain workflow is active.

## Safety notes

- OSINT/scraping/browser tools can cross privacy, ToS, or legal boundaries. Mark them sandbox/explicit-scope unless Ivan asks for a bounded use case.
- Do not copy third-party skills into live Hermes without reading README/SKILL.md, scanning secrets, and checking scripts/install hooks.
- If a repo is a full app/model stack, keep it as reference unless it clearly solves an active workflow better than existing Hermes tools.
