# Manual phone-code reauthorization for telegram-chip

Use this when QR login is not recognized, the user wants to authorize locally, or repeated QR attempts waste time.

## Principles

- Stop any running Telethon / telegram-chip processes first; one session string must not be shared by concurrent clients.
- Never print `TELEGRAM_SESSION_STRING` to chat or logs.
- Prefer a safe helper script that writes the session directly to `.env`.
- If the user is doing the auth themselves, give one complete copy/paste command block when asked, not a scattered checklist.
- 2FA password is entered only locally by the user, never in chat.

## Safe helper behavior

A good helper should:

1. Load `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` from `.env`.
2. Start `TelegramClient(StringSession(), api_id, api_hash)`.
3. Prompt locally for phone and login code.
4. Catch `SessionPasswordNeededError` and prompt locally with `getpass.getpass`.
5. Catch `PhoneCodeInvalidError` and print a short action message: use the newest code, digits only, retry.
6. Catch `PhoneCodeExpiredError` and print a short action message: rerun and request a fresh code.
7. On success, write `TELEGRAM_SESSION_STRING=<session>` directly into `.env`.
8. Print only verification facts such as `AUTHORIZED True`, `ENV_UPDATED True`, `ME_ID`, `USERNAME`.

## One-block local command shape

```bash
cd /path/to/telegram-chip && \
cp .env ".env.bak-before-phone-reauth-$(date +%Y%m%d-%H%M%S)" && \
.venv/bin/python safe_phone_reauth.py
```

If no helper exists yet, create it in the skill runtime or workspace, but avoid printing the generated session. The stock `generate-session.sh` may print the session string, so prefer a safe wrapper for guided user sessions.

## Invalid code pitfall

If Telethon raises:

```text
PhoneCodeInvalidError: The phone code entered was invalid
```

Do not treat it as a setup failure. Tell the user:

- use the newest Telegram code;
- enter digits only, no spaces;
- old codes become invalid once a new one is sent;
- confirm any Telegram “Was this you?” prompt;
- rerun the command for a fresh code if needed.
