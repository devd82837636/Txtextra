import asyncio
import os
import sys
import traceback
from io import StringIO
from time import time

from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import ENABLE_SHELL, OWNER_ID
from Extractor import app

# /eval and /sh are remote code execution. They are registered only when ENABLE_SHELL=true
# and are restricted to OWNER_ID (not to every sudo user).

if ENABLE_SHELL:
    _owner_only = filters.command(["eval", "x"]) & filters.user(OWNER_ID) & ~filters.forwarded & ~filters.via_bot
    _sh_only = filters.command("sh") & filters.user(OWNER_ID) & ~filters.forwarded & ~filters.via_bot

    async def aexec(code, client, message):
        namespace = {}
        exec("async def __aexec(client, message):\n" + "".join(f"    {line}\n" for line in code.split("\n")), globals(), namespace)
        return await namespace["__aexec"](client, message)

    async def _send_result(message, title, text, keyboard=None):
        body = f"<b>{title}</b>\n<pre>{text}</pre>"
        if len(body) > 4096:
            path = f"output_{message.id}.txt"
            with open(path, "w", encoding="utf8") as f:
                f.write(text)
            await message.reply_document(path, caption=f"<b>{title}</b> attached")
            os.remove(path)
        else:
            await message.reply_text(body, reply_markup=keyboard)

    @app.on_message(_owner_only)
    async def executor(client, message):
        if len(message.command) < 2:
            return await message.reply_text("<b>Usage:</b> /eval code")
        code = message.text.split(None, 1)[1]
        started = time()
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = out, err = StringIO(), StringIO()
        exc = None
        try:
            await aexec(code, client, message)
        except Exception:
            exc = traceback.format_exc()
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        result = exc or err.getvalue() or out.getvalue() or "Success"
        keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(f"⏳ {round(time() - started, 3)}s", callback_data="runtime")]])
        await _send_result(message, "Result", result, keyboard)

    @app.on_message(_sh_only)
    async def shellrunner(client, message):
        if len(message.command) < 2:
            return await message.reply_text("<b>Usage:</b> /sh git pull")
        cmd = message.text.split(None, 1)[1]
        proc = await asyncio.create_subprocess_shell(
            cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT
        )
        try:
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=120)
        except asyncio.TimeoutError:
            proc.kill()
            return await message.reply_text("<b>Timed out after 120s</b>")
        await _send_result(message, "Output", stdout.decode(errors="replace") or "None")

    @app.on_callback_query(filters.regex(r"^runtime$") & filters.user(OWNER_ID))
    async def runtime_cb(_, cq):
        await cq.answer("Done", show_alert=False)
