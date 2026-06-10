# QR login notes for telegram-chip

Use QR login when phone-code login repeatedly returns `The confirmation code has expired` or codes arrive too slowly.

## Reliable flow

1. Stop any active Telethon/login generator processes using the same session.
2. Start a QR login generator that calls Telethon `client.qr_login()`.
3. Send or show the **original QR image** generated from `qr_login.url`.
4. Do **not** screenshot, upscale, resize, recompress, or redraw the QR before scanning. Telegram may fail to recognize altered QR images.
5. If sending over a chat gateway, prefer the original PNG as a media/file attachment. Avoid generated “big screenshots” unless verified by scanning.
6. Scan immediately: Telegram app → Settings → Devices → Link Desktop Device.
7. On success, write the resulting `client.session.save()` value into `.env` as `TELEGRAM_SESSION_STRING` without printing it in chat/logs.

## Pitfalls observed

- `api.py` must not be used for interactive login. It should fail fast if `TELEGRAM_SESSION_STRING` is missing/expired.
- Phone-code login can report expired codes even when the user enters a recently received code; QR login is the better fallback.
- Resizing a QR with system image tools can make Telegram unable to recognize it even if the image looks readable to humans.
- `MEDIA:/path/to/file` delivery may silently mirror as text depending on gateway/context; if the user says there is no image, use an explicit send-message media delivery or ask them to open the local file directly.
