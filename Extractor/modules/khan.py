import logging
import os
import time

from Extractor import app
from Extractor.core.appx import parse_creds, safe_filename
from Extractor.core.http import aget, apost
from Extractor.core.logs import log_text

LOGGER = logging.getLogger(__name__)
BASE = "https://khanglobalstudies.com/api"


async def khan_login(app, message):
    input1 = await app.ask(
        message.chat.id,
        text="**Send ID & Password in this manner otherwise bot will not respond.\n\nSend like this:-  ID*Password**",
    )
    creds = parse_creds((input1.text or "").strip())
    try:
        await input1.delete(True)
    except Exception:
        pass
    if not creds:
        return await message.reply_text("Wrong format. Send like this: ID*Password")

    login_headers = {
        "Host": "khanglobalstudies.com",
        "content-type": "application/x-www-form-urlencoded",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/3.9.1",
    }
    try:
        response = await apost(f"{BASE}/login-with-password", headers=login_headers, data={"phone": creds[0], "password": creds[1]})
        if response.status_code != 200:
            return await message.reply_text("Login failed. Check your ID and password.")
        token = response.json()["token"]
    except Exception as e:
        LOGGER.warning("khan login failed: %s", type(e).__name__)
        return await message.reply_text("Login failed. Please try again later.")
    await message.reply_text("**Login Successful**")

    headers = {
        "Host": "khanglobalstudies.com",
        "authorization": f"Bearer {token}",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/3.9.1",
    }
    try:
        data = (await aget(f"{BASE}/user/v2/courses", headers=headers)).json()
        courses = {str(c["id"]): c["title"] for c in data}
    except Exception as e:
        LOGGER.warning("khan course list failed: %s", e)
        return await message.reply_text("Could not fetch your batches.")
    if not courses:
        return await message.reply_text("No batch found in this account.")

    listing = "BATCH-ID  - BATCH-NAME\n\n" + "".join(f"`{i}` - **{t}**\n\n" for i, t in courses.items())
    await message.reply_text(listing[:4000])

    input3 = await app.ask(message.chat.id, text="**Now send the Batch ID to Download**")
    batch_id = (input3.text or "").strip()
    if batch_id not in courses:
        return await message.reply_text("Invalid Batch ID.")
    batch_name = courses[batch_id]

    msg = await message.reply_text("**Prepared your course id**")
    try:
        lessons = (await aget(f"{BASE}/user/courses/{batch_id}/v2-lessons", headers=headers)).json()
        lesson_ids = [str(lesson["id"]) for lesson in lessons]
    except Exception as e:
        LOGGER.warning("khan lessons failed: %s", e)
        return await msg.edit_text("Could not fetch lessons.")
    await msg.edit_text("**Done your course id\n Now Extracting your course**")

    lines = []
    for lesson_id in lesson_ids:
        try:
            lesson = (await aget(f"{BASE}/lessons/{lesson_id}", headers=headers)).json()
            for video in lesson.get("videos", []):
                lines.append(f"{video.get('name')}: {video.get('video_url')}")
        except Exception as e:
            LOGGER.warning("khan lesson %s skipped: %s", lesson_id, e)

    if not lines:
        return await message.reply_text("No links found in this batch.")
    filename = f"{safe_filename(batch_name, 'KHAN-SIR')}_{message.chat.id}_{int(time.time())}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        await message.reply_document(
            document=filename, caption=f"**App Name: Khan-Sir\nBatch Name:** `{batch_name}`"
        )
        await log_text(app, f"Khan extraction done: batch {batch_id} by {message.chat.id}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)
