import logging

from pyrogram import enums
from pyrogram.errors import UserNotParticipant
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import CHANNEL_ID, SUDO_USERS
from Extractor.core import script
from Extractor.core.mongo.plans_db import is_premium

LOGGER = logging.getLogger(__name__)
_invite_link = None


async def chk_user(query, user_id):
    """Return 0 if the user may extract (premium or sudo), else alert them and return 1."""
    if user_id in SUDO_USERS or await is_premium(user_id):
        return 0
    await query.answer("Sir, you don't have premium access!!", show_alert=True)
    return 1


async def gen_link(app, chat_id):
    # export_chat_invite_link revokes the previous primary link, so create it once and reuse.
    global _invite_link
    if _invite_link is None:
        _invite_link = await app.export_chat_invite_link(chat_id)
    return _invite_link


async def subscribe(app, message):
    """Return 1 if the user must be stopped (not joined / banned / error), else None."""
    if not CHANNEL_ID:
        return None
    try:
        member = await app.get_chat_member(CHANNEL_ID, message.from_user.id)
        if member.status == enums.ChatMemberStatus.BANNED:
            await message.reply_text("Sorry Sir, You are Banned. Contact the support group.")
            return 1
    except UserNotParticipant:
        try:
            url = await gen_link(app, CHANNEL_ID)
        except Exception as e:
            LOGGER.error("Could not create invite link for CHANNEL_ID: %s", e)
            await message.reply_text("Something went wrong. Contact the support group.")
            return 1
        await message.reply_text(
            script.FORCE_MSG.format(message.from_user.mention),
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("🤖 ᴊᴏɪɴ ᴜᴘᴅᴀᴛᴇs ᴄʜᴀɴɴᴇʟ 🤖", url=url)]]
            ),
        )
        return 1
    except Exception as e:
        LOGGER.error("force-subscribe check failed: %s", e)
        await message.reply_text("Something went wrong. Contact the support group.")
        return 1
    return None


async def get_seconds(time_string):
    value = ""
    index = 0
    while index < len(time_string) and time_string[index].isdigit():
        value += time_string[index]
        index += 1
    unit = time_string[index:].strip()
    if not value:
        return 0
    value = int(value)
    units = {
        "s": 1,
        "min": 60,
        "hour": 3600,
        "day": 86400,
        "month": 86400 * 30,
        "year": 86400 * 365,
    }
    return value * units.get(unit, 0)
