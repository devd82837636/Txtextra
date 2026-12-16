"""Tiny built-in replacement for pyromod: `await app.ask(chat_id, text)` / `await app.listen(chat_id)`.

Adds two methods to the Client and one high-priority private-message handler that hands the
user's next message to whoever is waiting for it.
"""
import asyncio

from pyrogram import Client, filters

_waiters = {}  # chat_id -> Future


class ConversationCancelled(Exception):
    pass


async def listen(self, chat_id, timeout=300):
    old = _waiters.pop(chat_id, None)
    if old and not old.done():
        old.set_exception(ConversationCancelled("Replaced by a newer question."))
    fut = asyncio.get_running_loop().create_future()
    _waiters[chat_id] = fut
    try:
        return await asyncio.wait_for(fut, timeout)
    finally:
        if _waiters.get(chat_id) is fut:
            del _waiters[chat_id]


async def ask(self, chat_id, text, timeout=300, **kwargs):
    await self.send_message(chat_id, text, **kwargs)
    return await self.listen(chat_id, timeout=timeout)


def install(app):
    Client.listen = listen
    Client.ask = ask

    @app.on_message(filters.private & filters.incoming, group=-1)
    async def _deliver(client, message):
        fut = _waiters.get(message.chat.id)
        if fut is None or fut.done():
            return
        text = (message.text or "").strip().lower()
        if text in ("/cancel", "cancel"):
            fut.set_exception(ConversationCancelled("Cancelled."))
        else:
            fut.set_result(message)
        message.stop_propagation()
