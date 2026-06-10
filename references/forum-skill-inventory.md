# Forum-wide skill inventory from Telegram groups

Use this when the user asks to find/list skills shared in a Telegram group across all topics/threads.

## Workflow

1. Confirm the active runtime root first. For Ivan's Hermes setup, use `~/.hermes/skills/openclaw-imports/telegram-chip/`; do not use the OpenClaw copy unless explicitly requested.
2. Stop or avoid the local `api.py` Telethon process before running a one-off Telethon scraper against the same `TELEGRAM_SESSION_STRING`; restart the API and verify `/health` afterwards.
3. Find the target group via `iter_dialogs()` and match title/username. Record the numeric group id.
4. For forum topics, use Telethon `functions.messages.GetForumTopicsRequest`, not `functions.channels.GetForumTopicsRequest`:
   ```python
   from telethon import functions
   res = await client(functions.messages.GetForumTopicsRequest(
       peer=channel,
       q='',
       offset_date=offset_date,
       offset_id=offset_id,
       offset_topic=offset_topic,
       limit=100,
   ))
   ```
   `GetForumTopicsRequest` takes `peer=...`; `channel=...` is the wrong keyword for current Telethon.
5. Iterate full history with `client.iter_messages(channel, limit=None)`.
6. Map a message to a topic with:
   ```python
   rt = getattr(msg, 'reply_to', None)
   topic_id = getattr(rt, 'reply_to_top_id', None) or getattr(rt, 'reply_to_msg_id', None)
   ```
7. Treat these as strong skill candidates:
   - attachments ending in `.zip`, `.tar.gz`, `.tgz`, `.md`, especially `SKILL.md`;
   - message text containing `SKILL.md`, `skill`, `скилл`, `скил`, `навык`, `.hermes/skills`, `.openclaw/skills`;
   - GitHub repo links in candidate messages.
8. Download plausible archives/docs to a working directory under `~/.hermes/media_cache/`.
9. For `.zip` files, inspect inner paths for `SKILL.md`; parse YAML frontmatter fields `name:` and `description:`. If no frontmatter exists, infer from parent directory or archive filename.
10. Produce two outputs:
    - raw index with every candidate for audit;
    - cleaned index with deduped likely skill names, topic, date, message id, and source.

## Human20 research-skill scrape case

For a worked example of comparing Human20 API/catalog results against the live Telegram group, see `references/human20-research-scrape-case.md`. It includes the direct Telethon scrape pattern, research keyword buckets, GitHub URL normalization, prompt-injection search terms, and Ivan-facing verdict shape.

## Targeted lookup pattern

Use this narrower flow when Ivan asks to "find the skill/post about X" in a known Telegram forum group rather than requesting a full inventory:

1. Resolve the target forum by exact/near title via `iter_dialogs()` and print candidate titles/ids first when there are similarly named channels/groups.
2. Search with several synonym buckets, including likely misspellings and adjacent meanings. Example: for "антипром для ботов" search both prompt-injection terms (`антипромпт`, `prompt injection`, `hidden instructions`, `SkillSpector`) and bot-detection terms (`антидетект`, `stealth browser`, `bot detection`) before concluding.
3. If search output is noisy, do a full `iter_messages(..., limit=None)` scan with a compiled regex and preserve `msg_id`, `date`, `topic_id`, inferred `topic_title`, attachments, and first text chunk.
4. Fetch the best candidate messages again by id with `get_messages(..., ids=...)` to extract Telegram entities and inline buttons; important links are often stored as `MessageEntityTextUrl` rather than plain text.
5. For private supergroup/forum links, construct review links as `https://t.me/c/<internal_chat_id>/<msg_id>` where `<internal_chat_id>` is the numeric supergroup id without the `-100` prefix.
6. In the final answer, separate: exact match, likely intended result, adjacent/alternate interpretation. This avoids pretending a fuzzy search found an exact term.

## Human20 direct research scrape

For the Human20 workshop/group specifically, see `references/human20-direct-research-scrape.md`. It captures the proven direct Telegram/Telethon pattern for finding research-related GitHub links and prompt-injection/security mentions, including entity/button URL extraction, raw CSV outputs, curated Markdown output, and direct-vs-API comparison notes.

## Pitfalls

- Keyword extraction creates many false positives from summaries and discussion messages. Keep a raw candidate file, but give the user a cleaned likely-skill list.
- Bot summary threads can mention skills without being the original post. Preserve `msg_id`, `date`, and `topic_title` so the source can be reviewed.
- Collections such as `awesome-openclaw-skills`, `social-media-skills`, or `cloud-skills` should be marked as collections, not flattened unless the user asks for every item inside external repos.
- After scraping with a direct Telethon client, restart the local telegram-chip API if you stopped it, then verify `http://127.0.0.1:8080/health` returns `telegram_connected: true`.
