import asyncio
import logging
import os
import time

import aiohttp

from Extractor.core.appx import (
    APPX_LOGIN_HEADERS,
    decrypt,
    get_json,
    loads_lenient,
    normalize_host,
    parse_creds,
    reply_chunks,
    safe_filename,
    userid_from_token,
)
from Extractor.core.http import apost
from Extractor.core.logs import log_text

LOGGER = logging.getLogger(__name__)


async def handle_course(session, sem, api_base, course_id, subject_id, topic_id, hdr1):
    """Return 'title:link' lines for one topic."""
    lines = []
    async with sem:
        r3 = await get_json(
            session,
            f"{api_base}/get/livecourseclassbycoursesubtopconceptapiv3?courseid={course_id}&subjectid={subject_id}&topicid={topic_id}&conceptid=&start=-1",
            hdr1,
        )
    for entry in r3.get("data") or []:
        async with sem:
            r4 = await get_json(
                session,
                f"{api_base}/get/fetchVideoDetailsById?course_id={course_id}&video_id={entry.get('id')}&ytflag=0&folder_wise_course=0",
                hdr1,
            )
        data = r4.get("data") if isinstance(r4, dict) else None
        if not isinstance(data, dict):
            continue
        try:
            title = data.get("Title", "")
            download_link = data.get("download_link", "")
            if download_link:
                lines.append(f"{title}:{decrypt(download_link)}")
            else:
                for link in data.get("encrypted_links", []):
                    if link.get("path"):
                        lines.append(f"{title}:{decrypt(link['path'])}")
                        break
            if data.get("material_type") == "VIDEO":
                for field in ("pdf_link", "pdf_link2"):
                    if data.get(field):
                        lines.append(f"{title}:{decrypt(data[field])}")
        except Exception as e:
            LOGGER.warning("skipping item %s: %s", entry.get("id"), e)
    return lines


async def appex_v3_txt(app, message, api, name):
    host = normalize_host(api)
    api_base = f"https://{host}"

    input1 = await app.ask(message.chat.id, text="Send Id*password or Token")
    raw_text = (input1.text or "").strip()
    try:
        await input1.delete(True)
    except Exception:
        pass

    creds = parse_creds(raw_text)
    if creds:
        try:
            response = loads_lenient(
                (await apost(f"{api_base}/post/userLogin", data={"email": creds[0], "password": creds[1]}, headers=APPX_LOGIN_HEADERS)).text
            )
            userid = str(response["data"]["userid"])
            token = response["data"]["token"]
        except Exception as e:
            LOGGER.warning("appx v3 login failed for %s: %s", host, type(e).__name__)
            return await message.reply_text("Please try again later. Maybe Password Wrong")
        await message.reply_text("**Login Successful✅**")
    else:
        token = raw_text
        userid = userid_from_token(token)
        await message.reply_text("**Login with Token Successful✅**")

    hdr1 = {
        "Client-Service": "Appx",
        "source": "website",
        "Auth-Key": "appxapi",
        "Authorization": token,
        "User-ID": userid,
    }

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
        courses = {}
        listing = "𝗕𝗔𝗧𝗖𝗛 𝗜𝗗 ➤ 𝗕𝗔𝗧𝗖𝗛 𝗡𝗔𝗠𝗘\n\n"
        mc1 = await get_json(session, f"{api_base}/get/get_all_purchases?userid={userid}&item_type=10", hdr1)
        for item in mc1.get("data") or []:
            for ct in item.get("coursedt", []):
                courses[str(ct.get("id"))] = ct.get("course_name")
        if not courses:
            mc2 = await get_json(session, f"{api_base}/get/mycourseweb?userid={userid}", hdr1)
            for item in mc2.get("data") or []:
                courses[str(item.get("id"))] = item.get("course_name")
        if not courses:
            return await message.reply_text("No course found in ID")
        for cid, cname in courses.items():
            listing += f"**`{cid}`   -   `{cname}`**\n\n"

        await reply_chunks(message, f"𝗔𝗽𝗽𝘅 𝗟𝗼𝗴𝗶𝗻 𝗦𝘂𝗰𝗲𝘀𝘀✅\n\n{listing}")
        input2 = await app.ask(message.chat.id, text="**Now send the Course ID to Download**")
        course_id = (input2.text or "").strip()
        try:
            await input2.delete(True)
        except Exception:
            pass
        if course_id not in courses:
            return await message.reply_text("Invalid Course ID.")
        await message.reply_text("EXTRACTING YOUR LINKS PLEASE WAIT.")
        await log_text(app, f"Appx v3 extraction started: {host} course {course_id} by {message.chat.id}")

        sem = asyncio.Semaphore(10)
        tasks = []
        subjects = await get_json(
            session, f"{api_base}/get/allsubjectfrmlivecourseclass?courseid={course_id}&start=-1", hdr1
        )
        for subject in subjects.get("data") or []:
            sid = subject.get("subjectid")
            topics = await get_json(
                session, f"{api_base}/get/alltopicfrmlivecourseclass?courseid={course_id}&subjectid={sid}&start=-1", hdr1
            )
            for topic in topics.get("data") or []:
                tasks.append(handle_course(session, sem, api_base, course_id, sid, topic.get("topicid"), hdr1))
        lines = []
        for result in await asyncio.gather(*tasks, return_exceptions=True):
            if isinstance(result, Exception):
                LOGGER.warning("topic failed: %s", result)
            else:
                lines.extend(result)

    if not lines:
        return await message.reply_text("No links found in this course.")
    filename = f"{safe_filename(course_id)}_{safe_filename(courses[course_id])}_{message.chat.id}_{int(time.time())}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        await app.send_document(message.chat.id, filename, caption=f"App Name: {name}\nBatch Name: {courses[course_id]}")
    except Exception as e:
        LOGGER.error("sending document failed: %s", e)
        await message.reply_text("An error occurred while sending the document. Please try again later.")
    finally:
        if os.path.exists(filename):
            os.remove(filename)
