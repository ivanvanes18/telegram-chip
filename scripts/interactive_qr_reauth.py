#!/usr/bin/env python3
"""Interactive Telegram QR reauth for telegram-chip.

Run from the telegram-chip skill directory. Generates a fresh QR, opens it
locally on macOS, handles Telegram 2FA via local getpass, and writes
TELEGRAM_SESSION_STRING to .env without printing it.
"""

import asyncio
import getpass
import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import PasswordHashInvalidError, SessionPasswordNeededError
from telethon.sessions import StringSession

SKILL_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = SKILL_DIR / ".env"
QR_PATH = Path.home() / ".hermes" / "media_cache" / "telegram_login_qr_interactive.png"
URL_PATH = Path.home() / ".hermes" / "media_cache" / "telegram_login_qr_interactive_url.txt"


def upsert_env_session(session_string: str) -> None:
    text = ENV_PATH.read_text(encoding="utf-8") if ENV_PATH.exists() else ""
    lines = text.splitlines()
    out = []
    updated = False
    for line in lines:
        if line.startswith("TELEGRAM_SESSION_STRING="):
            out.append("TELEGRAM_SESSION_STRING=" + session_string)
            updated = True
        else:
            out.append(line)
    if not updated:
        out.append("TELEGRAM_SESSION_STRING=" + session_string)
    ENV_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")


async def main() -> int:
    import qrcode

    os.chdir(SKILL_DIR)
    load_dotenv(ENV_PATH)
    api_id_raw = os.getenv("TELEGRAM_API_ID", "").strip()
    api_hash = os.getenv("TELEGRAM_API_HASH", "").strip()
    if not api_id_raw or not api_hash:
        print("ERROR: TELEGRAM_API_ID / TELEGRAM_API_HASH missing in .env", flush=True)
        return 1

    QR_PATH.parent.mkdir(parents=True, exist_ok=True)
    client = TelegramClient(StringSession(), int(api_id_raw), api_hash)
    await client.connect()
    try:
        qr_login = await client.qr_login()
        img = qrcode.make(qr_login.url)
        img.save(QR_PATH)
        URL_PATH.write_text(qr_login.url, encoding="utf-8")
        print(f"QR_PATH={QR_PATH}", flush=True)
        print("Opening QR locally. Scan it in Telegram: Settings -> Devices -> Link Desktop Device", flush=True)
        subprocess.run(["open", "-a", "Preview", str(QR_PATH)], check=False)

        try:
            await qr_login.wait(timeout=300)
        except SessionPasswordNeededError:
            print("2FA required. Enter Telegram cloud password below. It will not be printed.", flush=True)
            twofa_value = getpass.getpass("2FA password (local only): ")
            try:
                await client.sign_in(password=twofa_value)
            except PasswordHashInvalidError:
                print("ERROR: invalid 2FA password. QR was accepted, but Telegram 2FA password was wrong or empty.", flush=True)
                return 5

        ok = await client.is_user_authorized()
        print("AUTHORIZED", ok, flush=True)
        if not ok:
            return 2
        me = await client.get_me()
        upsert_env_session(client.session.save())
        print("ENV_UPDATED True", flush=True)
        print("ME_ID", getattr(me, "id", ""), flush=True)
        print("USERNAME", getattr(me, "username", "") or "", flush=True)
        return 0
    finally:
        await client.disconnect()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
