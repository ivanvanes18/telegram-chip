# Telegram user-session reauthorization and recovery

Use this when `telegram-chip` has API credentials but the user session is expired or invalid.

## Symptoms

- `api.py` exits during startup after Telethon prints `Please enter your phone (or bot token)`.
- `TelegramClient(...).is_user_authorized()` returns `False` for the configured `TELEGRAM_SESSION_STRING`.
- Startup error says `TELEGRAM_SESSION_STRING is not authorized or has expired`.

## Correct recovery path

1. Do not start `api.py` to perform login. The API process is non-interactive and should fail clearly if the user session is invalid.
2. Stop/avoid all other Telethon processes that might use the same string.
3. Run `./generate-session.sh` from the `telegram-chip` directory in a PTY/interactive terminal.
4. User enters:
   - phone number,
   - Telegram login code,
   - 2FA password if enabled.
5. When prompted to update local `.env`, answer `y`.
6. Verify authorization with a small Telethon probe that calls `is_user_authorized()` but never prints the session string.
7. Only after authorization succeeds, start `api.py` and check `/health`.

## Secret-handling rule

Never print or paste `TELEGRAM_SESSION_STRING`. If comparing candidate session strings from backups, compare only lengths/fingerprints or test authorization in-process without exposing the value. If the runtime blocks secret reads, stop and ask the user to perform the copy locally instead of trying to bypass the guard.

## Backup/session reuse note

Old OpenClaw backups may contain `.env` files with a `TELEGRAM_SESSION_STRING`, but the strings are often duplicated stale copies. Testing `is_user_authorized()` is the only meaningful check; matching length alone is not evidence that the session works.
