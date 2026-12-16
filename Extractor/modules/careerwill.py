import logging
import os
import time

import cloudscraper
from pyrogram import filters

from config import BCOV_POLICY, SUDO_USERS
from Extractor import app
from Extractor.core.appx import parse_creds, safe_filename
from Extractor.core.http import acall

LOGGER = logging.getLogger(__name__)
BASE = "https://elearn.crwilladmin.com/api/v5"
_scraper = cloudscraper.create_scraper()


async def _get(url, headers, **kwargs):
    return (await acall(_scraper.get, url, headers=headers, **kwargs)).json()


@app.on_message(filters.command(["cw"]) & filters.user(SUDO_USERS))
async def cw_command(client, message):
    await career_willl(client, message)


async def career_willl(app, message):
    file_path = None
    try:
        input1 = await app.ask(message.chat.id, "Send ID*Password or Token")
        raw_text = (input1.text or "").strip()
        headers = {
            "authority": "elearn.crwilladmin.com",
            "accept": "application/json",
            "content-type": "application/x-www-form-urlencoded",
            "origin": "https://web.careerwill.com",
            "user-agent": "okhttp/5.2",
            "referer": "https://web.careerwill.com/",
        }

        creds = parse_creds(raw_text)
        if creds:
            try:
                await input1.delete(True)
            except Exception:
                pass
            response = await acall(
                _scraper.post, f"{BASE}/login-other", headers=headers, data={"email": creds[0], "password": creds[1]}
            )
            token = response.json()["data"].get("token")
            if not token:
                return await app.send_message(message.chat.id, "Login failed. Check your ID and password.")
        else:
            token = raw_text

        headers["token"] = f"{token}"
        batch_data = (await _get(f"{BASE}/my-batch", headers))["data"]["batchData"]
        if not batch_data:
            return await app.send_message(message.chat.id, "No batch found in this account.")
        details = [f"{b.get('id')} ☆ {b.get('batchName')} by {b.get('instructorName')}" for b in batch_data]
        await app.send_message(message.chat.id, "\n".join(details)[:4000])

        course_id = (await app.ask(message.chat.id, "Please input your Course ID")).text.strip()
        info = (await _get(f"{BASE}/batch-detail/{course_id}", headers))["data"]["class_list"]
        file_path = f"{safe_filename(info['id'])}_{safe_filename(info['batchName'])}_{message.chat.id}_{int(time.time())}.txt"

        topics = (await _get(f"{BASE}/batch-topic/{course_id}?type=class", headers))["data"]["batch_topic"]
        lines = []
        for topic in topics:
            detail = await _get(f"{BASE}/batch-detail/{course_id}?topicId={topic.get('id')}", headers)
            for lesson in reversed(detail["data"]["class_list"]["classes"]):
                try:
                    lesson_url = (await _get(f"{BASE}/class-detail/{lesson.get('id')}", headers))["data"]["class_detail"]["lessonUrl"]
                    if lesson_url.startswith(("62", "63")):
                        vt = (
                            await _get(
                                f"{BASE}/livestreamToken?base=web&module=batch&type=brightcove&vid={lesson.get('id')}", headers
                            )
                        )["data"]["token"]
                        playback = await _get(
                            f"https://edge.api.brightcove.com/playback/v1/accounts/6206459123001/videos/{lesson_url}",
                            {"BCOV-POLICY": BCOV_POLICY},
                        )
                        src = next((s.get("src") for s in playback.get("sources", []) if s.get("ext_x_version") == "4"), "")
                        lines.append(f"{lesson.get('lessonName')}: {src}&bcov_auth={vt}")
                    else:
                        lines.append(f"{lesson.get('lessonName')}: https://www.youtube.com/embed/{lesson_url}")
                except Exception as e:
                    LOGGER.warning("careerwill lesson %s skipped: %s", lesson.get("id"), e)

        if not lines:
            return await app.send_message(message.chat.id, "No links found in this batch.")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        await app.send_document(message.chat.id, file_path)
    except Exception as e:
        LOGGER.warning("careerwill failed: %s", e)
        await app.send_message(message.chat.id, f"An error occurred: {e}")
    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
