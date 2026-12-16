import asyncio
import logging
import os
import time

import aiohttp
import cloudscraper

from Extractor import app
from Extractor.core.appx import (
    APPX_LOGIN_HEADERS,
    decode_base64,
    decrypt,
    get_json,
    loads_lenient,
    normalize_host,
    parse_creds,
    reply_chunks,
    safe_filename,
    userid_from_token,
)
from Extractor.core.http import acall
from Extractor.core.logs import log_text

LOGGER = logging.getLogger(__name__)


async def fetch_item_details(session, sem, api, course_id, item, headers):
    """Return the 'title:link' lines for one item."""
    lines = []
    async with sem:
        r4 = await get_json(
            session,
            f"https://{api}/get/fetchVideoDetailsById?course_id={course_id}&folder_wise_course=1&ytflag=0&video_id={item.get('id')}",
            headers,
        )
    data = r4.get("data") if isinstance(r4, dict) else None
    if not isinstance(data, dict):
        return lines
    try:
        title = data.get("Title", "")
        download_link = data.get("download_link", "")
        if download_link:
            lines.append(f"{title}:{decrypt(download_link)}")
        else:
            for link in data.get("encrypted_links", []):
                path, key = link.get("path"), link.get("key")
                if path and key:
                    lines.append(f"{title}:{decrypt(path)}*{decode_base64(decrypt(key))}")
                    break
        if data.get("material_type") == "VIDEO":
            for field in ("pdf_link", "pdf_link2"):
                if data.get(field):
                    lines.append(f"{title}:{decrypt(data[field])}")
    except Exception as e:
        LOGGER.warning("skipping item %s: %s", item.get("id"), e)
    return lines


async def fetch_folder_contents(session, sem, api, course_id, folder_id, headers, depth=0):
    if depth > 10:
        return []
    async with sem:
        j = await get_json(
            session,
            f"https://{api}/get/folder_contentsv2?course_id={course_id}&parent_id={folder_id}",
            headers,
        )
    return await collect(session, sem, api, course_id, j.get("data") or [], headers, depth)


async def collect(session, sem, api, course_id, items, headers, depth=0):
    tasks = []
    for item in items:
        if item.get("material_type") == "FOLDER":
            tasks.append(fetch_folder_contents(session, sem, api, course_id, item["id"], headers, depth + 1))
        else:
            tasks.append(fetch_item_details(session, sem, api, course_id, item, headers))
    lines = []
    for result in await asyncio.gather(*tasks, return_exceptions=True):
        if isinstance(result, Exception):
            LOGGER.warning("sub-task failed: %s", result)
        else:
            lines.extend(result)
    return lines


async def appex_v2_txt(app, message, api, name):
    api = normalize_host(api)
    raw_url = f"https://{api}/post/userLogin"
    input1 = await app.ask(
        message.chat.id,
        text="Send **ID & Password** in this manner, otherwise, the bot will not respond.\n\nSend like this: **ID*Password**\n\nOr send your **Token** directly.",
    )
    raw_text = (input1.text or "").strip()

    creds = parse_creds(raw_text)
    if creds:
        try:
            await input1.delete(True)
        except Exception:
            pass
        try:
            scraper = cloudscraper.create_scraper()
            res = await acall(
                scraper.post, raw_url, data={"email": creds[0], "password": creds[1]}, headers=APPX_LOGIN_HEADERS
            )
            output = loads_lenient(res.text)
            userid = str(output["data"]["userid"])
            token = output["data"]["token"]
        except Exception as e:
            LOGGER.warning("appx v2 login failed for %s: %s", api, type(e).__name__)
            return await message.reply_text("Please try again later. Maybe Password Wrong")
    else:
        token = raw_text
        userid = userid_from_token(token)

    hdr1 = {
        "Client-Service": "Appx",
        "source": "website",
        "Auth-Key": "appxapi",
        "Authorization": token,
        "User-ID": userid,
    }
    await message.reply_text("** Login Successful✅**")

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
        j1 = await get_json(session, f"https://{api}/get/get_all_purchases?userid={userid}&item_type=10", hdr1)

        courses = {}
        listing = "**COURSE-ID  -  COURSE NAME**\n\n"
        for item in j1.get("data") or []:
            for ct in item.get("coursedt", []):
                courses[str(ct.get("id"))] = ct.get("course_name")
                listing += f"**`{ct.get('id')}`   -   `{ct.get('course_name')}`**\n\n"
        if not courses:
            return await message.reply_text("No course found in this account.")

        await reply_chunks(message, f"**YOU HAVE THESE COURSES:**\n\n{listing}")
        input2 = await app.ask(message.chat.id, text="**Now send the Course ID to Download**")
        course_id = (input2.text or "").strip()
        if course_id not in courses:
            return await message.reply_text("Invalid Course ID.")
        await message.reply_text("wait extracting your batch")
        await log_text(app, f"Appx v2 extraction started: {api} course {course_id} by {message.chat.id}")

        j2 = await get_json(session, f"https://{api}/get/folder_contentsv2?course_id={course_id}&parent_id=-1", hdr1)
        sem = asyncio.Semaphore(10)
        lines = await collect(session, sem, api, course_id, j2.get("data") or [], hdr1)

    filename = f"{safe_filename(courses[course_id])}_{message.chat.id}_{int(time.time())}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + ("\n" if lines else ""))
        if not lines:
            return await message.reply_text("No links found in this course.")
        await app.send_document(message.chat.id, filename, caption=f"App Name: {name}\nBatch Name: {courses[course_id]}")
        await message.reply_text("Done✅")
    finally:
        if os.path.exists(filename):
            os.remove(filename)
