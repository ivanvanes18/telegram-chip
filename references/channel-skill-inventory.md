# Telegram channel skill inventory

Use this when Иван asks to inventory skills/tools posted in a plain Telegram channel such as `https://t.me/human20`. This differs from forum-topic scraping: channels have one linear history and no topic enumeration.

## Workflow

1. Confirm target root before direct Telethon access. For Hermes, use:
   `~/.hermes/skills/openclaw-imports/telegram-chip/`
2. Stop the running `telegram-chip` API before direct Telethon scraping with the same `TELEGRAM_SESSION_STRING`; restart it after the scrape and verify `/health`.
3. Resolve the channel from the public username/link with the authorized Telethon client.
4. Iterate full history with `client.iter_messages(channel, limit=None)`.
5. Keep raw candidate messages that contain signals such as:
   - `skill`, `skills`, `скилл`, `скилы`, `навык`, `навыки`, `SKILL.md`
   - GitHub / ClawHub / package links
   - obvious list formats like `Топ-5 скиллов`, `Repo Radar`, `навык дня`
6. Extract candidates from three places:
   - GitHub/ClawHub URLs (repo slug is usually the best name),
   - explicit numbered/bulleted lists,
   - direct text mentions like `Скилл: X`, `называется X`, `npx skills add ...`.
7. Deduplicate by normalized lowercase name, but keep message id/date/source in the output.
8. Do a manual cleanup pass. Automatic extraction produces many false positives: people names, generic words (`Agent`, `Codex`), website names, and ordinary repos that are not skills.
9. Save both artifacts:
   - raw/audit index (`skills_index.md` + `.csv`),
   - curated human-facing summary (`skills_curated.md`).
10. Restart the API and verify:
    `curl -fsS http://127.0.0.1:8080/health` returns `telegram_connected:true`.

## Output format for Иван

Keep the Telegram reply short:
- channel name/link,
- messages scanned,
- raw candidates count,
- curated artifact path(s) as `MEDIA:/...`,
- short preview of the most important skills.

Do not paste a 100+ item list into Telegram unless Иван explicitly asks; send the Markdown/CSV files instead.

## Pitfalls

- Do not treat public channel links as forum groups; `GetForumTopicsRequest` is only for forum supergroups.
- Do not leave the API down after direct Telethon scraping.
- Do not use OpenClaw paths unless Иван explicitly asked for OpenClaw; his Hermes setup lives under `~/.hermes/skills/openclaw-imports/telegram-chip/`.
- Do not capture transient auth/API conflicts as a negative rule. The durable pattern is: stop the API, scrape directly, restart and health-check.
