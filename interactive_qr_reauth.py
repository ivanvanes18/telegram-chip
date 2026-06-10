#!/usr/bin/env python3
"""Interactive Telegram QR reauth for Hermes telegram-chip.

- Generates a fresh Telegram QR login token.
- Opens the generated PNG locally.
- If Telegram 2FA is enabled, asks for the cloud password locally via getpass.
- Writes TELEGRAM_SESSION_STRING to .env without printing it.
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

SKILL_DIR = Path(__file__).resolve().parent
ENV_PATH = SKILL_DIR / ".env"
QR_PATH = Path.home() / ".hermes" / "media_cache" / "telegram_login_qr_interactive.png"
URL_PATH = Path.home() / ".hermes" / "media_cache" / "telegram_login_qr_interactive_url.txt"


def upsert_env_session(session_string: str) -> None:
    text = ENV_PATH.read_text(encoding="utf-8") if ENV_PATH.exists() else ""
    lines = text.splitlines()
    output = []
    updated = False
    for line in lines:
        if line.startswith("TELEGRAM_SESSION_STRING="):
            output.append("TELEGRAM_SESSION_STRING=" + session_string)
            updated = True
        else:
            output.append(line)
    if not updated:
        output.append("TELEGRAM_SESSION_STRING=" + session_string)
    ENV_PATH.write_text("\n".join(output) + "\n", encoding="utf-8")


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
            signed = False
            for attempt in range(1, 4):
                twofa_value = getpass.getpass(f"2FA password attempt {attempt}/3 (local only): ")
                try:
                    await client.sign_in(password=twofa_value)
                    signed = True
                    break
                except PasswordHashInvalidError:
                    print("ERROR: invalid 2FA password for this Telegram account. Try again carefully.", flush=True)
            if not signed:
                print("FAILED_2FA: QR was accepted, but 2FA password was rejected 3 times.", flush=True)
                return 5
        except Exception as e:
            print(f"ERROR_DURING_QR_WAIT: {type(e).__name__}: {e}", flush=True)
            return 6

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
