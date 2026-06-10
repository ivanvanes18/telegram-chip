# Hermes vs OpenClaw telegram-chip authorization routing

Session lesson: when the user asks to authorize or configure **Hermes** telegram-chip, do not operate in `~/.openclaw/skills/telegram-chip` just because OpenClaw was discussed earlier. Use the active Hermes profile skill directory.

## Correct target paths

- Hermes default profile skill: `~/.hermes/skills/openclaw-imports/telegram-chip/`
- OpenClaw copy, only if explicitly requested: `~/.openclaw/skills/telegram-chip/`

Before generating or replacing `TELEGRAM_SESSION_STRING`, confirm the target by the user wording:

- “у тебя в хермесе”, “Hermes skill”, “хермес” → use `~/.hermes/...`
- “OpenClaw”, “опенклав” → use `~/.openclaw/...`

## Safe manual phone-code helper pattern

Prefer a helper that writes `TELEGRAM_SESSION_STRING` directly to `.env` and never prints it. It should catch common Telethon login errors and print concise operator guidance:

- `PhoneCodeInvalidError` → newest code required
- `PhoneCodeExpiredError` → request a fresh code
- `SessionPasswordNeededError` → ask for local-only Telegram 2FA password
- `PasswordHashInvalidError` → code accepted, 2FA password wrong/empty
- `PhonePasswordFloodError` → stop retrying; Telegram login flood limit

Do not ask the user to paste 2FA or session string into chat.

## QR fallback caveat

QR login can be launched locally and the raw generated PNG can be sent as media, but if the user says Telegram does not recognize the QR, switch to phone-code login instead of repeatedly redrawing or transforming the QR. Repeated phone/2FA attempts may trigger flood limits; stop after `PhonePasswordFloodError` and wait rather than looping.
