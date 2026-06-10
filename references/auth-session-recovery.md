# Telegram user session recovery notes

Use this when `TELEGRAM_SESSION_STRING` exists but Telethon reports `authorized False`, or `api.py` tries to prompt for `Please enter your phone (or bot token)` and fails under a non-interactive process.

## Safe recovery order

1. Stop all Telethon/API processes using the same session string.
2. Prefer local, interactive re-auth on the machine that owns `.env`:
   ```bash
   cd /Users/aiasistans/.hermes/skills/openclaw-imports/telegram-chip
   ./generate-session.sh
   ```
3. User enters phone, Telegram code, and 2FA password locally. Do not ask the user to send 2FA password in chat.
4. Answer `y` to `Update local .env automatically?`.
5. Verify authorization without printing secrets:
   ```bash
   set -a && . ./.env && set +a
   .venv/bin/python - <<'PY'
   import os, asyncio
   from telethon import TelegramClient
   from telethon.sessions import StringSession
   async def main():
       client = TelegramClient(StringSession(os.environ['TELEGRAM_SESSION_STRING']), int(os.environ['TELEGRAM_API_ID']), os.environ['TELEGRAM_API_HASH'])
       await client.connect()
       print('authorized', await client.is_user_authorized())
       await client.disconnect()
   asyncio.run(main())
   PY
   ```
6. Start `api.py` only after authorization is true.

## QR login pitfalls

- QR tokens are short-lived. Start QR generation only when the user is ready to scan immediately.
- Send the original QR image. Do not upscale, screenshot, or recompress it; Telegram/mobile scanner may fail after transformation.
- If sending QR via a chat gateway, also capture and send the raw `tg://login?...` URL for direct opening on the phone.
- If 2FA is enabled, QR/code login may still require local password entry. Do not collect or type the 2FA password for the user.
- If QR delivery through Telegram is unreliable, stop remote attempts and instruct the user to run the generator locally and open the generated PNG on the Mac.

## Non-interactive API startup

`api.py` should not call `client.start()` in a way that prompts for a phone. For a server process, use an existing `StringSession`, connect, check `is_user_authorized()`, and fail clearly if the session is missing or expired.
