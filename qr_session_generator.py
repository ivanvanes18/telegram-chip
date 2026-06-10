#!/usr/bin/env python3
"""
Telegram QR Session String Generator.

Generates TELEGRAM_SESSION_STRING for telegram-chip using Telegram QR login.
The session string is written directly to .env and is never printed to stdout.
"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.sessions import StringSession


def load_config() -> tuple[int, str]:
    load_dotenv()
    api_id_raw = os.getenv("TELEGRAM_API_ID", "").strip()
    api_hash = os.getenv("TELEGRAM_API_HASH", "").strip()

    if not api_id_raw or not api_hash:
        print("Error: TELEGRAM_API_ID and TELEGRAM_API_HASH must be set in .env")
        sys.exit(1)

    try:
        api_id = int(api_id_raw)
    except ValueError:
        print("Error: TELEGRAM_API_ID must be an integer")
        sys.exit(1)

    return api_id, api_hash


def upsert_env_session(session_string: str, env_path: Path) -> None:
    if not env_path.exists():
        env_path.write_text("", encoding="utf-8")

    lines = env_path.read_text(encoding="utf-8").splitlines(keepends=True)
    updated = False

    for i, line in enumerate(lines):
        if line.startswith("TELEGRAM_SESSION_STRING="):
            lines[i] = f"TELEGRAM_SESSION_STRING={session_string}\n"
            updated = True
            break

    if not updated:
        lines.append(f"TELEGRAM_SESSION_STRING={session_string}\n")

    env_path.write_text("".join(lines), encoding="utf-8")


async def generate_session_qr(api_id: int, api_hash: str) -> str:
    import qrcode

    client = TelegramClient(StringSession(), api_id, api_hash)
    await client.connect()

    try:
        if not await client.is_user_authorized():
            qr_login = await client.qr_login()
            media_dir = Path.home() / ".hermes" / "media_cache"
            media_dir.mkdir(parents=True, exist_ok=True)
            qr_path = media_dir / "telegram_login_qr.png"

            img = qrcode.make(qr_login.url)
            img.save(qr_path)
            url_path = media_dir / "telegram_login_qr_url.txt"
            url_path.write_text(qr_login.url, encoding="utf-8")

            print(f"QR_PATH={qr_path}", flush=True)
            print(f"URL_PATH={url_path}", flush=True)
            print(f"LOGIN_URL={qr_login.url}", flush=True)
            print("Open Telegram on your phone: Settings -> Devices -> Link Desktop Device, then scan the QR.", flush=True)
            print("Waiting for authorization...", flush=True)

            try:
                await qr_login.wait(timeout=300)
            except SessionPasswordNeededError:
                print("2FA password is required; QR login cannot continue non-interactively here.", flush=True)
                raise

            print("QR login accepted.", flush=True)

        return client.session.save()
    finally:
        await client.disconnect()


def main() -> None:
    api_id, api_hash = load_config()
    try:
        session_string = asyncio.run(generate_session_qr(api_id, api_hash))
    except Exception as e:
        print(f"Error: {e}")
        print("Failed to generate session string.")
        sys.exit(1)

    upsert_env_session(session_string, Path(".env"))
    print("Authentication successful. .env updated.")


if __name__ == "__main__":
    main()
