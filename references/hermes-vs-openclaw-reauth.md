# Hermes vs OpenClaw telegram-chip reauth notes

Use this when the user asks to authorize or troubleshoot **Hermes** telegram-chip while OpenClaw copies also exist on disk.

## Key lesson

Do not assume the OpenClaw copy is the target just because recent work happened in `~/.openclaw`. For Hermes sessions, the active skill copy is usually under:

```bash
~/.hermes/skills/openclaw-imports/telegram-chip
```

OpenClaw may have a separate copy under:

```bash
~/.openclaw/skills/telegram-chip
```

Those copies can both contain `.env`, `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, and `TELEGRAM_SESSION_STRING`. Updating the wrong one wastes login attempts and can trigger Telegram flood limits.

## Safe target selection

1. Identify what the user asked for: Hermes vs OpenClaw.
2. For Hermes, operate only under `~/.hermes/skills/openclaw-imports/telegram-chip` unless the user explicitly says otherwise.
3. Before auth, check for active Telethon/API processes using the target skill path.
4. Back up the target `.env` before writing a new session string.
5. Never print `TELEGRAM_SESSION_STRING`.

## QR + 2FA pattern

Telegram QR login can be accepted and still require Telegram cloud 2FA. If `qr_login.wait()` raises `SessionPasswordNeededError`, continue locally by asking for 2FA with `getpass.getpass()` and then call:

```python
await client.sign_in(password=password)
```

Do not tell the user QR is invalid just because the non-interactive QR helper fails at 2FA. If the QR reached `SessionPasswordNeededError`, the QR worked; the remaining blocker is 2FA.

## Flood-limit pattern

If `PhonePasswordFloodError` appears, stop all login attempts. Repeated phone-code or password attempts can extend Telegram's anti-flood window. Wait until the limit clears, then retry only when the Telegram cloud password is known.
