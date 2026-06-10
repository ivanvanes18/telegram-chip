#!/usr/bin/env python3
"""Safe Telegram phone-code reauth for telegram-chip.

Writes TELEGRAM_SESSION_STRING to .env without printing it.
"""

import asyncio
import getpass
import os
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import PhoneCodeExpiredError, PhoneCodeInvalidError, PhonePasswordFloodError, PasswordHashInvalidError, SessionPasswordNeededError
from telethon.sessions import StringSession

ENV_PATH = Path(__file__).resolve().parent / ".env"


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
    load_dotenv(ENV_PATH)
    api_id_raw = os.getenv("TELEGRAM_API_ID", "").strip()
    api_hash = os.getenv("TELEGRAM_API_HASH", "").strip()
    if not api_id_raw or not api_hash:
        print("ERROR: TELEGRAM_API_ID / TELEGRAM_API_HASH missing in .env")
        return 1

    phone = input("Phone (+7...): ").strip()
    if not phone:
        print("ERROR: phone is required")
        return 1

    client = TelegramClient(StringSession(), int(api_id_raw), api_hash)
    await client.connect()
    try:
        try:
            await client.send_code_request(phone)
        except PhonePasswordFloodError:
            print("ERROR: Telegram login flood limit. Too many login/password attempts. Stop retrying and wait before requesting a new code.")
            return 6
        print("Code sent. Check Telegram app/SMS.")
        code = input("Login code: ").strip().replace(" ", "")
        try:
            await client.sign_in(phone=phone, code=code)
        except PhoneCodeInvalidError:
            print("ERROR: invalid login code. Run again and use the newest Telegram code.")
            return 3
        except PhoneCodeExpiredError:
            print("ERROR: login code expired. Run again and request a fresh code.")
            return 4
        except SessionPasswordNeededError:
            twofa_value = getpass.getpass("2FA password (local only): ")
            try:
                await client.sign_in(password=twofa_value)
            except PasswordHashInvalidError:
                print("ERROR: invalid 2FA password. Code was accepted, but Telegram 2FA password was wrong or empty.")
                return 5

        ok = await client.is_user_authorized()
        print("AUTHORIZED", ok)
        if not ok:
            return 2

        me = await client.get_me()
        upsert_env_session(client.session.save())
        print("ENV_UPDATED True")
        print("ME_ID", getattr(me, "id", ""))
        print("USERNAME", getattr(me, "username", "") or "")
        return 0
    finally:
        await client.disconnect()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
