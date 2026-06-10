# Telegram Chip: reauth, 2FA, and direct Telethon scrape notes

Session learning from reauthorizing `telegram-chip` and scraping Human20 Telegram history.

## Safe reauth principles

- Never ask Ivan to paste Telegram 2FA passwords, codes, or session strings into chat.
- For phone-code auth, use a local script that reads the code/2FA from terminal and writes `TELEGRAM_SESSION_STRING` to `.env` without printing it.
- If Telegram returns `PhonePasswordFloodError` / “too many attempts”, stop. Do not keep requesting codes or QR tokens; it can extend the lock. Wait until Telegram releases the limit.
- QR login can still require 2FA after a successful scan. A non-interactive QR script will fail at that point; use an interactive local terminal script that asks for the cloud password with `getpass`.

## Direct Telethon scraping while API server is running

The local `telegram-chip` API server holds a Telethon client/session. For large direct Telethon history exports, avoid session conflicts:

1. Stop the running API background process intentionally.
2. Run the direct Telethon scrape/export.
3. Restart the API server.
4. Verify:

```bash
curl -fsS --max-time 5 http://127.0.0.1:8080/health
```

Expected:

```json
{"status":"ok","telegram_connected":true}
```

When an old background process later reports exit code `-15`, explain that it was intentionally killed and point to the new live process/health check.

## Local QR display pitfall

A QR sent through Telegram can be stale or previewed badly. If the user says Telegram reports “invalid QR”, regenerate a fresh QR and open the PNG locally on the Mac, e.g. via Preview, then have Ivan scan that local window.
