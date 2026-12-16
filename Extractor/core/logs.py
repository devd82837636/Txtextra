import logging

from config import LOG_CHANNEL

LOGGER = logging.getLogger(__name__)


async def log_text(app, text):
    """Send an admin log line. Never pass tokens or passwords here."""
    if not LOG_CHANNEL:
        return
    try:
        await app.send_message(LOG_CHANNEL, text)
    except Exception as e:
        LOGGER.warning("log channel send failed: %s", e)


async def log_file(app, path, caption=""):
    if not LOG_CHANNEL:
        return
    try:
        await app.send_document(LOG_CHANNEL, path, caption=caption)
    except Exception as e:
        LOGGER.warning("log channel file send failed: %s", e)
