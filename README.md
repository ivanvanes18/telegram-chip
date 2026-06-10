# telegram-chip

Single-client Telegram integration built on Telethon.

## What it provides

- HTTP API (FastAPI, default `:8080`)
- Optional MCP stdio server
- Optional sales webhook hooks
- Chat export (`tgdl`-style JSON)

## Architecture

One Telethon client is the source of truth. All operations should go through that single process.

## Configuration

Use `.env` in this folder.

Required:

```env
TELEGRAM_API_ID=...
TELEGRAM_API_HASH=...
TELEGRAM_SESSION_STRING=...
```

Optional:

```env
TELEGRAM_SESSION_NAME=telegram_session
SALES_WEBHOOK_URL=http://localhost:18789/api/cron/wake
SALES_MONITORED_USERS=12345,67890
```

## Recommended authorization flow (important)

1. Obtain `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` at `https://my.telegram.org/apps`.
   - Prefer mobile internet without Wi‑Fi/VPN, or use a fresh private/incognito browser session.
2. Put API credentials into `.env`.
3. Run:

```bash
./generate-session.sh
```

4. Complete prompts:
   - phone number (`+...`),
   - login code from Telegram,
   - 2FA password (if enabled).
5. Verify session string:

```bash
grep '^TELEGRAM_SESSION_STRING=' .env
```

## Security rules

- Treat `TELEGRAM_SESSION_STRING` like a password.
- Never send it in chats/issues/logs.
- If leaked, revoke/regenerate immediately.
- Do not run multiple Telethon processes with the same session string.
- Keep Telethon isolated to `skills/telegram-chip-ws/.venv` and access Telegram from other code only via HTTP API.

## Run API

```bash
.venv/bin/python api.py
```

Health check:

```bash
curl http://127.0.0.1:8080/health
```

## Main endpoints

- `GET /health`
- `GET /chats/{chat_id}/messages?limit=50`
- `POST /messages/send`
- `POST /messages/edit`
- `POST /messages/delete`
- `POST /tgdl/export?chat_id=<id>&limit=500`

## MCP stdio (optional)

Use `main.py` only when MCP tool integration is needed. If HTTP API is enough, keep MCP disabled.

## Troubleshooting quick hits

- `AuthKeyDuplicatedError` → stop all parallel clients, generate new session string.
- API not starting → check `.env`, port 8080 conflict, stale lock file.
- Auth problems on my.telegram.org → retry via mobile internet or private/incognito session.
