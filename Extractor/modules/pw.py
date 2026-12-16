import logging
import math
import os
import time

from config import PW_CLIENT_SECRET
from Extractor import app
from Extractor.core.appx import safe_filename
from Extractor.core.http import aget, apost

LOGGER = logging.getLogger(__name__)
ORG_ID = "5eb393ee95fab7468a79d189"
API = "https://api.penpencil.co"


async def get_otp(message, phone_no):
    headers = {
        "Content-Type": "application/json",
        "Client-Id": ORG_ID,
        "Client-Type": "WEB",
        "Client-Version": "2.6.12",
        "Integration-With": "Origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
    }
    payload = {"username": phone_no, "countryCode": "+91", "organizationId": ORG_ID}
    try:
        response = await apost(f"{API}/v1/users/get-otp", params={"smsType": "0"}, headers=headers, json=payload)
        response.raise_for_status()
        return True
    except Exception as e:
        LOGGER.warning("pw get_otp failed: %s", e)
        await message.reply_text("**Failed to Generate OTP**")
        return False


async def get_token(message, phone_no, otp):
    payload = {
        "username": phone_no,
        "otp": otp,
        "client_id": "system-admin",
        "client_secret": PW_CLIENT_SECRET,
        "grant_type": "password",
        "organizationId": ORG_ID,
        "latitude": 0,
        "longitude": 0,
    }
    headers = {
        "Content-Type": "application/json",
        "Client-Id": ORG_ID,
        "Client-Type": "WEB",
        "Client-Version": "2.6.12",
        "Integration-With": "",
        "Randomid": "990963b2-aa95-4eba-9d64-56bb55fca9a9",
        "Referer": "https://www.pw.live/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
    }
    try:
        r = await apost(f"{API}/v3/oauth/token", json=payload, headers=headers)
        r.raise_for_status()
        return r.json()["data"]["access_token"]
    except Exception as e:
        LOGGER.warning("pw get_token failed: %s", e)
        await message.reply_text("**Failed to Generate Token**")
        return None


async def pw_mobile(app, message):
    lol = await app.ask(message.chat.id, text="**ENTER YOUR PW MOBILE NO. WITHOUT COUNTRY CODE.**")
    phone_no = (lol.text or "").strip()
    if not phone_no.isdigit():
        return await message.reply_text("Invalid mobile number.")
    if not await get_otp(message, phone_no):
        return
    lol2 = await app.ask(message.chat.id, text="**ENTER YOUR OTP SENT ON YOUR MOBILE NO.**")
    otp = (lol2.text or "").strip()
    token = await get_token(message, phone_no, otp)
    if not token:
        return
    await message.reply_text(f"**YOUR TOKEN** => `{token}`")
    await pw_login(app, message, token)


async def pw_token(app, message):
    lol3 = await app.ask(message.chat.id, text="**ENTER YOUR PW ACCESS TOKEN**")
    token = (lol3.text or "").strip()
    if not token:
        return await message.reply_text("Empty token.")
    await pw_login(app, message, token)


async def pw_login(app, message, token):
    headers = {
        "Host": "api.penpencil.co",
        "authorization": f"Bearer {token}",
        "client-id": ORG_ID,
        "client-version": "12.84",
        "user-agent": "Android",
        "randomid": "e4307177362e86f1",
        "client-type": "MOBILE",
        "device-meta": "{APP_VERSION:12.84,DEVICE_MAKE:Asus,DEVICE_MODEL:ASUS_X00TD,OS_VERSION:6,PACKAGE_NAME:xyz.penpencil.physicswalb}",
        "content-type": "application/json; charset=UTF-8",
    }
    params = {
        "mode": "1", "filter": "false", "exam": "", "amount": "", "organisationId": ORG_ID,
        "classes": "", "limit": "20", "page": "1", "programId": "", "ut": "1652675230446",
    }
    try:
        batches = (await aget(f"{API}/v3/batches/my-batches", params=params, headers=headers)).json()["data"]
    except Exception as e:
        LOGGER.warning("pw batches failed: %s", e)
        return await message.reply_text("Could not fetch batches. Is the token valid?")
    if not batches:
        return await message.reply_text("No batch found in this account.")

    text = "**You have these Batches :-\n\nBatch ID   :   Batch Name**\n\n"
    for b in batches:
        text += f"**{b['name']}**   :   `{b['_id']}`\n"
    await message.reply_text(text[:4000])
    batch_id = (await app.ask(message.chat.id, text="**Now send the Batch ID to Download**")).text.strip()
    if batch_id not in {str(b["_id"]) for b in batches}:
        return await message.reply_text("Invalid Batch ID.")

    try:
        details = (await aget(f"{API}/v3/batches/{batch_id}/details", headers=headers, params=params)).json()
        subjects = details.get("data", {}).get("subjects", [])
    except Exception:
        return await message.reply_text("Could not fetch batch details.")
    if not subjects:
        return await message.reply_text("No subjects found in this batch.")

    listing = "**Subject   :   SubjectId**\n\n"
    all_ids = ""
    for subject in subjects:
        listing += f"**{subject.get('subject')}**   :   `{subject.get('subjectId')}`\n"
        all_ids += f"{subject.get('subjectId')}&"
    await message.reply_text(listing[:4000])

    answer = await app.ask(
        message.chat.id,
        text=f"Now send the **Subject IDs** to Download\n\nSend like this **1&2&3&4** so on\nor copy paste or edit **below ids** according to you :\n\n**Enter this to download full batch :-**\n`{all_ids}`"[:4000],
    )
    wanted = [x.strip() for x in (answer.text or "").split("&") if x.strip()]
    by_id = {str(s.get("subjectId")): s for s in subjects}

    lines = []
    try:
        for sid in wanted:
            subject = by_id.get(sid)
            if not subject:
                continue
            pages = max(1, math.ceil(int(subject.get("tagCount") or 0) / 20))
            for page in range(1, pages + 1):
                data = (
                    await aget(
                        f"{API}/v3/batches/{batch_id}/subject/{sid}/topics",
                        params={"page": str(page)},
                        headers=headers,
                    )
                ).json().get("data") or []
                for topic in data:
                    lines.append(f"{subject.get('subject')} | {topic.get('name')}: {topic.get('_id')}")
    except Exception as e:
        LOGGER.warning("pw topics failed: %s", e)
        await message.reply_text(f"Stopped early: {e}")

    if not lines:
        return await message.reply_text("Nothing found for the selected subjects.")
    filename = f"PW_{safe_filename(batch_id)}_{message.chat.id}_{int(time.time())}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        await app.send_document(message.chat.id, filename)
    finally:
        if os.path.exists(filename):
            os.remove(filename)
