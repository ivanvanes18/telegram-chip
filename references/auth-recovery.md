# Telegram auth recovery notes

Use when `telegram-chip` cannot start because the Telethon user session is missing, expired, or not authorized.

## Symptoms

- `authorized False` from a direct Telethon `is_user_authorized()` check.
- `api.py` startup logs contain `Please enter your phone (or bot token)` followed by `EOFError` / startup failure.
- `RuntimeError: TELEGRAM_SESSION_STRING is not authorized or has expired`.
- Phone-code login repeatedly returns `The confirmation code has expired` despite using a fresh code.

## Correct recovery path

1. Stop any active `telegram-chip` / Telethon process using the same session string.
2. Prefer interactive local regeneration:
   ```bash
   cd ~/.hermes/skills/openclaw-imports/telegram-chip
   ./generate-session.sh
   ```
3. If phone-code login is flaky or codes expire immediately, use QR login as fallback:
   - start a QR generator that writes the resulting `TELEGRAM_SESSION_STRING` directly to `.env`;
   - save the QR image under `~/.hermes/media_cache/`;
   - deliver the image as `MEDIA:/absolute/path/to/telegram_login_qr.png`;
   - do not print the session string in chat or logs.
4. Verify after regeneration:
   ```bash
   cd ~/.hermes/skills/openclaw-imports/telegram-chip
   set -a && . ./.env && set +a
   .venv/bin/python - <<'PY'
   import os, asyncio
   from telethon import TelegramClient
   from telethon.sessions import StringSession

   async def main():
       client = TelegramClient(
           StringSession(os.environ['TELEGRAM_SESSION_STRING']),
           int(os.environ['TELEGRAM_API_ID']),
           os.environ['TELEGRAM_API_HASH'],
       )
       await client.connect()
       print('authorized', await client.is_user_authorized())
       await client.disconnect()

   asyncio.run(main())
   PY
   ```
5. Start `api.py` only after `authorized True`.

## Pitfalls

- `api.py` is not an auth flow. It must not prompt for phone/code in a background process.
- Never ask the user to paste 2FA passwords or session strings into chat.
- Telegram login codes are short-lived; if one fails, request a new code rather than retrying the old one.
- If the user asks for “only QR”, reply with only the `MEDIA:` line for the QR image.
