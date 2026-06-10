---
name: telegram-chip
description: Unified Telegram core (HTTP API + MCP stdio + tgdl + sales hooks) with single-session Telethon architecture. Use when setting up Telegram automation, reading/sending Telegram messages via local API, exporting chat history, or troubleshooting Telethon auth/session conflicts.
metadata: {"clawdbot": {"always": false}}
---

# telegram-chip

Unified Telegram core with a single Telethon client and optional sales hooks.

## Session references

- `references/reauth-and-direct-scrape.md` — safe Telegram reauthorization with 2FA/flood-limit handling, QR pitfalls, and the stop-scrape-restart API pattern for direct Telethon exports.

## Hermes vs OpenClaw path guardrail

When this skill is used from Hermes, operate under `~/.hermes/skills/...`, not `~/.openclaw/skills/...`, unless Ivan explicitly asks for OpenClaw. This matters for Telegram session strings, reauth scripts, patched helpers, and API restarts.

See `references/reauth-and-scraping-pitfalls.md` for the proven QR/2FA reauthorization flow, Telegram flood-limit behavior, and the stop-API → direct Telethon scrape → restart-API pattern.

## Correct authorization procedure (important)

Use this exact order:

1. Confirm the target runtime root before touching files:
   - Hermes skill setup: `~/.hermes/skills/openclaw-imports/telegram-chip/` by default.
   - OpenClaw skill setup: `~/.openclaw/skills/telegram-chip/` only when the user explicitly asks for OpenClaw.
   Ivan has both systems; do not drift from Hermes into OpenClaw because of previous context.
2. Prepare `.env` with `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` in the target skill directory.
3. Stop any active Telethon/telegram-chip process using the same session string.
4. Run `./generate-session.sh` or the safer non-printing helper and complete interactive login:
   - phone number (`+7...`),
   - Telegram login code,
   - 2FA password (if enabled; do not ask the user to paste this into chat).
5. Verify `TELEGRAM_SESSION_STRING` is present in `.env` and `is_user_authorized()` returns `True`.
6. Start only one active Telethon process for this session string.

If phone-code login repeatedly says the confirmation code expired, switch to QR login rather than looping on codes. Save the QR image under `~/.hermes/media_cache/`, show the **original generated PNG** locally (prefer `open -a Preview <png>` on macOS) or send it as `MEDIA:/absolute/path.png`, and write the resulting session directly to `.env` without printing it. Do **not** upscale, screenshot, redraw, recompress, or otherwise transform the QR before scanning; Telegram may fail to recognize altered QR images. If Telegram says a delivered QR is invalid, generate a fresh token and open the local PNG directly instead of relying on the chat-rendered media; if the media line does not render, send it as a separate native Telegram media message. If the user asks for “only QR”, reply with only the media attachment line. If QR scan succeeds but Telethon raises `SessionPasswordNeededError`, continue with an interactive QR helper that asks for the Telegram cloud 2FA password locally via `getpass` and then calls `client.sign_in(password=...)`; never ask the user to paste that password into chat. If phone-code login raises `PhonePasswordFloodError`, stop retrying and wait before requesting another code.

If QR login reaches `SessionPasswordNeededError`, the QR was accepted and the remaining blocker is Telegram cloud 2FA. Continue in a local terminal with `getpass.getpass()` and `await client.sign_in(password=password)`; never ask the user to send the 2FA password in chat.

When both Hermes and OpenClaw copies exist, confirm the target root before auth. For Hermes telegram-chip, use `~/.hermes/skills/openclaw-imports/telegram-chip`; do not update `~/.openclaw/skills/telegram-chip` unless the user explicitly asked for OpenClaw.

See `references/auth-session-recovery.md`, `references/auth-recovery.md`, `references/auth-recovery-and-qr-login.md`, `references/qr-login.md`, `references/telegram-auth-qr.md`, and `references/hermes-vs-openclaw-reauth.md` for recovery runbooks, verification probes, QR delivery pitfalls, non-interactive startup checks, path-selection pitfalls, and safe handling rules.

For group-wide skill discovery across Telegram forum topics, use `references/forum-skill-inventory.md`: it covers topic enumeration, full-history scraping, archive/frontmatter parsing, false-positive cleanup, and API restart verification.

For plain Telegram channel skill inventories, use `references/channel-skill-inventory.md`: it covers linear-history scraping, skill-candidate extraction, manual cleanup, artifact output, and API restart verification.

## Auth recovery and QR fallback

If `api.py` logs `Please enter your phone (or bot token)` during startup, do **not** keep restarting the API: the service has fallen into Telethon's interactive login path. Patch/startup-check the API so it fails clearly when `TELEGRAM_SESSION_STRING` is missing or `is_user_authorized()` is false, then regenerate the session.

If repeated fresh phone codes return `The confirmation code has expired`, switch to QR login instead of looping on SMS/app codes. A safe QR helper should save the QR image to `~/.hermes/media_cache/telegram_login_qr.png`, wait for Telegram mobile scan, write the new session string directly to `.env`, and never print the raw session string.

When reauthorizing from a chat-driven session, avoid legacy helper paths that print the raw `TELEGRAM_SESSION_STRING` or run `grep '^TELEGRAM_SESSION_STRING=' .env` after generation. Prefer a non-printing QR helper: back up `.env`, generate the QR PNG, send/show the original PNG, write the session directly to `.env`, then verify with `is_user_authorized()` while printing only booleans/account metadata. If QR times out, regenerate a fresh QR instead of reusing the old image. See `references/nonprinting-qr-reauth.md`.

Detailed recovery notes: `references/auth-recovery.md`.

Reusable helper: `scripts/interactive_qr_reauth.py` performs local QR login, handles Telegram 2FA via local `getpass`, and updates `.env` without printing `TELEGRAM_SESSION_STRING`.

For Hermes-vs-OpenClaw root selection during telegram-chip reauth, safe phone-code commands, and 2FA pitfalls, see `references/hermes-vs-openclaw-reauth.md`.

For expired-session recovery, non-interactive API startup failures, and safe backup-string testing, see `references/reauth-and-session-recovery.md`.

For Hermes-vs-OpenClaw path selection during telegram-chip reauthorization, safe phone-code error handling, QR recognition pitfalls, and flood-limit behavior, see `references/hermes-vs-openclaw-auth-routing.md`.

## Credential acquisition recommendations

When obtaining `TELEGRAM_API_ID` / `TELEGRAM_API_HASH` at `my.telegram.org/apps`:
- Prefer phone mobile internet (without Wi‑Fi/VPN), **or**
- Use a clean private/incognito browser session.

This reduces auth friction and weird web-session/cache issues.

## Hard rules

- Never share `TELEGRAM_SESSION_STRING` in chats/logs.
- If session leaks, revoke/regenerate immediately.
- One session string must not be used by multiple concurrent Telethon processes (prevents `AuthKeyDuplicatedError`).
- Use HTTP API (`api.py`) as the only integration point.
- Do not use direct Telethon imports outside this skill runtime (`skills/telegram-chip/.venv`).
- Sending a message from Ivan's user Telegram account is a side effect. It requires explicit user approval for the exact destination and message text. Safe workflow: discover dialogs/topics read-only, identify the candidate chat/topic, draft the message, then ask for approval before calling `send_message`/Telethon send APIs.
- For Telegram forum chats, topic discovery may require `telethon.tl.functions.messages.GetForumTopicsRequest` rather than the `channels` namespace depending on Telethon version. If import from `channels` fails, retry with `messages.GetForumTopicsRequest` instead of concluding forum topics are unavailable.

See `README.md` and `TROUBLESHOOTING.md` for full setup and failure recovery.
