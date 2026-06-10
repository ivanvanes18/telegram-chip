# Non-printing QR reauth for telegram-chip

Use this when an existing `TELEGRAM_SESSION_STRING` is present but `is_user_authorized()` returns `False`, or when phone-code login is likely to leak secrets or loop on expired codes.

## Durable lesson

Some legacy helpers may print the raw `TELEGRAM_SESSION_STRING` to stdout or run `grep '^TELEGRAM_SESSION_STRING=' .env` after generation. Do not use those paths in chat-driven sessions unless they have been patched first: the session string is equivalent to a password.

## Safe pattern

1. Stop all active Telethon / telegram-chip clients using this session.
2. Back up `.env` locally.
3. Generate a fresh QR login with `TelegramClient(StringSession(), api_id, api_hash).qr_login()`.
4. Save the QR PNG directly under an allowed media directory, e.g. `~/.hermes/media_cache/telegram_chip_login_qr.png`.
5. Send/show the original PNG as a native media attachment. Do not screenshot, upscale, redraw, or recompress it.
6. Wait for scan with a short timeout, normally 90–120 seconds. If it times out, regenerate a new QR immediately; QR images expire quickly.
7. After successful scan, write `client.session.save()` directly into `.env` as `TELEGRAM_SESSION_STRING=...` without printing it.
8. Verify with a separate `is_user_authorized()` probe that prints only booleans and non-secret account metadata.

## 2FA handling

If QR login raises `SessionPasswordNeededError`, do not ask the user to paste the 2FA password into chat. Either:

- switch to a local interactive terminal prompt (`getpass.getpass`) on the user's machine, or
- ask the user to complete the 2FA challenge inside Telegram's own UI if available.

## Verification probe shape

The verification output should be limited to:

- `api_id_present True/False`
- `api_hash_present True/False`
- `session_present True/False`
- `authorized True/False`
- optional `me_id` / `me_username`

Never print the session string itself, and avoid `grep TELEGRAM_SESSION_STRING .env` in logs.