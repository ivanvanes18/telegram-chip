# Telegram auth recovery and QR login notes

Use this when `telegram-chip` cannot start because the stored user session is missing, expired, or unauthorized.

## Symptoms

- `api.py` logs `Please enter your phone (or bot token)` and then fails under uvicorn / background process.
- Explicit session check returns `authorized False`.
- Startup error says `TELEGRAM_SESSION_STRING is not authorized or has expired`.
- SMS/app login codes repeatedly fail as expired, usually because a previous code was invalidated by a new request or the user responds too slowly.

## Durable fix pattern

1. Stop all Telethon processes using the same session.
2. Generate a fresh session locally; do not try to let the HTTP API do interactive login.
3. Prefer the normal generator first:
   ```bash
   cd /Users/aiasistans/.hermes/skills/openclaw-imports/telegram-chip
   ./generate-session.sh
   ```
4. If code login is painful, use a QR-login generator that:
   - creates a new `TelegramClient(StringSession(), api_id, api_hash)`;
   - calls `client.qr_login()`;
   - saves the QR as a local image under `~/.hermes/media_cache/`;
   - waits for scan;
   - writes the new `TELEGRAM_SESSION_STRING` into `.env` without printing it.
5. Verify with a direct `is_user_authorized()` check and only then start `api.py`.

## QR delivery pitfall

Sending `MEDIA:/path/to/qr.png` in the final assistant answer may not always render as a usable Telegram image in the current chat. If the user specifically needs to scan it from Telegram, use `send_message(target='telegram', message='MEDIA:/absolute/path.png')` to send a separate native media message. If that still fails, make the QR larger (for example 1200×1200 PNG) and send that.

## Security

- Never print or paste `TELEGRAM_SESSION_STRING` into chat.
- It is acceptable to read/copy it locally only with explicit user approval and without displaying it.
- Never ask the user to send 2FA passwords in chat. Phone login codes are still sensitive; prefer QR if possible.
