# Telegram-chip reauthorization and scraping pitfalls

Use this reference for Hermes/OpenClaw-style Telegram skill reauthorization, QR login, and direct Telethon history scraping.

## Profile/path pitfall

Ivan explicitly corrected this: when working in Hermes, operate under `~/.hermes/skills/...`, not `~/.openclaw/skills/...`, unless he explicitly asks for OpenClaw.

Typical Hermes path from this session:

```text
/Users/aiasistans/.hermes/skills/openclaw-imports/telegram-chip
```

Do not patch or reauthorize the OpenClaw copy by inertia.

## Safe reauth pattern

- Phone-code flow can hit Telegram flood limits after repeated wrong 2FA attempts. Stop retrying when Telegram reports flood/too many attempts.
- If code is accepted but 2FA fails, the issue is the Telegram cloud password, not the SMS/Telegram login code.
- Never ask Ivan to paste Telegram 2FA/passwords into chat; he enters them locally.
- QR login may accept the QR and then require 2FA. The script must handle `SessionPasswordNeededError` and prompt locally via `getpass`, ideally with a few attempts and clean error messages.
- If Telegram says the QR is invalid, regenerate and display it locally; chat media can be stale or distorted.

## Direct Telethon scraping vs local API

The local telegram-chip API holds the Telethon session. For direct Telethon scripts that iterate dialogs/messages, stop the API first to avoid session conflicts, then restart it and verify `/health` after scraping.

Verification shape:

```bash
curl -fsS --max-time 3 http://127.0.0.1:8080/health
# expect: {"status":"ok","telegram_connected":true}
```

When sending summaries back, distinguish intentionally killed old background process notifications from current API process status.
