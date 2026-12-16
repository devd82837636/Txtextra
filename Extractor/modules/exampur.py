import logging
import os
import time
import urllib.parse

import cloudscraper

from Extractor import app
from Extractor.core.appx import loads_lenient, parse_creds, safe_filename
from Extractor.core.http import acall, aget
from Extractor.core.logs import log_text

LOGGER = logging.getLogger(__name__)
BASE = "https://auth.exampurcache.xyz"


async def exampur_txt(app, message):
    login_headers = {
        "appauthtoken": "no_token",
        "User-Agent": "Dart/2.15(dart:io)",
        "content-type": "application/json; charset=UTF-8",
        "Accept-Encoding": "gzip",
        "host": "auth.exampurcache.xyz",
    }
    input1 = await app.ask(
        message.chat.id,
        text="Send **ID & Password** in this manner otherwise bot will not respond.\n\nSend like this:-  **ID*Password**",
    )
    creds = parse_creds((input1.text or "").strip())
    try:
        await input1.delete(True)
    except Exception:
        pass
    if not creds:
        return await message.reply_text("Wrong format. Send like this: ID*Password")

    scraper = cloudscraper.create_scraper()
    info = {"phone_ext": "91", "phone": "", "email": creds[0], "password": creds[1]}
    try:
        res = await acall(scraper.post, f"{BASE}/auth/login", data=info)
        token = loads_lenient(res.text)["data"]["authToken"]
    except Exception as e:
        LOGGER.warning("exampur login failed: %s", type(e).__name__)
        return await message.reply_text("Login failed. Check your ID and password.")

    hdr1 = {
        "appauthtoken": token,
        "User-Agent": "Dart/2.15(dart:io)",
        "Accept-Encoding": "gzip",
        "host": "auth.exampurcache.xyz",
    }
    lol = await message.reply_text("**login Successful**")

    try:
        batches = (await aget(f"{BASE}/mycourses", headers=hdr1)).json()["data"]
    except Exception:
        return await lol.edit_text("Could not fetch your batches.")
    if not batches:
        return await lol.edit_text("No batch found in this account.")
    valid_batches = {str(b["_id"]) for b in batches}
    listing = "".join(f"```{b['_id']}```      - **{b['title']}**\n\n" for b in batches)
    await lol.edit_text(f"**You have these batches :-**\n\n**BATCH-ID - BATCH NAME - INSTRUCTOR**\n\n{listing}"[:4000])

    input2 = await app.ask(message.chat.id, text="**Now send the Batch ID to Download**")
    batch_id = (input2.text or "").strip()
    if batch_id not in valid_batches:
        return await message.reply_text("Invalid Batch ID.")

    try:
        subjects = (await aget(f"{BASE}/course_subject/{batch_id}", headers=hdr1)).json()["data"]
    except Exception:
        return await message.reply_text("Could not fetch subjects.")
    ids = "&".join(str(s["_id"]) for s in subjects)
    await message.reply_text(f"```{ids}```"[:4000])

    input4 = await app.ask(
        message.chat.id,
        text=f"Now send the **Topic IDs** to Download\n\nSend like this **1&2&3&4** so on\nor copy paste or edit **below ids** according to you :\n\n**Enter this to download full batch :-**\n```{ids}```"[:4000],
    )
    topic_ids = [t.strip() for t in (input4.text or "").split("&") if t.strip()]

    lines = []
    try:
        for topic_id in topic_ids:
            chapters = (await aget(f"{BASE}/course_material/chapter/{topic_id}/{batch_id}", headers=hdr1)).json()["data"]
            for chapter in chapters:
                encoded = urllib.parse.quote(str(chapter), safe="")
                encoded = encoded.replace("%28", "(").replace("%29", ")").replace("%26", "&")
                materials = (
                    await aget(f"{BASE}/course_material/material/{topic_id}/{batch_id}/{encoded}", headers=hdr1)
                ).json()["data"]
                for item in materials:
                    lines.append(f"{item['title']}:{item['video_link']}")
    except Exception as e:
        LOGGER.warning("exampur extraction error: %s", e)
        await message.reply_text(f"Stopped early: {e}")

    if not lines:
        return await message.reply_text("No links found.")
    filename = f"Exampur_{safe_filename(batch_id)}_{message.chat.id}_{int(time.time())}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        await message.reply_document(filename)
        await log_text(app, f"Exampur extraction done: batch {batch_id} by {message.chat.id}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)
    await message.reply_text("Done")
