import asyncio
import importlib
import logging
import os
import threading
from logging.handlers import RotatingFileHandler

from pyrogram import idle

LOGGER = logging.getLogger("Extractor")


def _setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(name)s - %(message)s",
        datefmt="%d-%b-%y %H:%M:%S",
        handlers=[
            RotatingFileHandler("log.txt", maxBytes=5_000_000, backupCount=3),
            logging.StreamHandler(),
        ],
        force=True,
    )


def _run_web():
    from web import web_app

    web_app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), use_reloader=False)


async def _boot():
    from Extractor import app, info_bot
    from Extractor.modules import ALL_MODULES

    for module in ALL_MODULES:
        importlib.import_module("Extractor.modules." + module)

    await app.start()
    await info_bot()
    LOGGER.info("Bot started successfully")
    try:
        await idle()
    finally:
        await app.stop()
        LOGGER.info("Bot stopped")


def run():
    _setup_logging()
    threading.Thread(target=_run_web, daemon=True).start()
    asyncio.get_event_loop().run_until_complete(_boot())


if __name__ == "__main__":
    run()
