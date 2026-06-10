# Telegram auth QR/session lessons

Use when regenerating `TELEGRAM_SESSION_STRING` for telegram-chip.

## Non-interactive API startup

`api.py` must not be used as an interactive login path. In a background/uvicorn process, `TelethonClient.start()` may prompt for `phone or bot token` and then fail with EOF/timeout. The API should instead:

1. Build `TelegramClient(StringSession(TELEGRAM_SESSION_STRING), api_id, api_hash)`.
2. `await client.connect()`.
3. Check `await client.is_user_authorized()`.
4. If false, fail clearly: regenerate session with `./generate-session.sh` or QR generator.

## QR login delivery pitfalls

QR login tokens are short-lived. Forwarding QR images through the same Telegram chat can fail because of delivery delay, compression/preview behavior, or the user not seeing the media quickly enough.

Preferred order:

1. If the user can access the machine UI: run the QR generator locally and immediately `open ~/.hermes/media_cache/telegram_login_qr.png`.
2. If the user cannot access the machine UI: prefer code login via `./generate-session.sh` because it only needs a fresh Telegram code.
3. If QR must be sent through chat:
   - send the **original PNG** generated from `client.qr_login().url`; do not resize, screenshot, or recompress it;
   - also persist/send the raw `tg://login?token=...` URL while the process is waiting;
   - keep the waiting process alive and poll it after the user scans.

## Security

- Never print or send `TELEGRAM_SESSION_STRING` to chat.
- It is OK to print/send the short-lived QR login URL only while the QR-login process is active; it expires quickly and is not the persistent session secret.
- Do not ask the user to send 2FA password in chat. If 2FA is required, have the user run the generator locally.
