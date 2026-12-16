import base64
import json
import re
from base64 import b64decode

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# Appx apps share one fixed AES key/IV for their link payloads.
_KEY = b"638udh3829162018"
_IV = b"fedcba9876543210"


def decrypt(enc):
    """Decrypt an Appx 'base64[:suffix]' payload. Returns '' for empty input."""
    raw = b64decode(enc.split(":")[0])
    if len(raw) == 0:
        return ""
    cipher = AES.new(_KEY, AES.MODE_CBC, _IV)
    return unpad(cipher.decrypt(raw), AES.block_size).decode("utf-8")


def decode_base64(encoded_str):
    try:
        return base64.b64decode(encoded_str).decode("utf-8")
    except Exception as e:
        return f"Error decoding string: {e}"


def parse_creds(text):
    """'id*password' -> (id, password); None when the text is not in that form."""
    if "*" not in (text or ""):
        return None
    user, password = text.split("*", 1)
    user, password = user.strip(), password.strip()
    if not user or not password:
        return None
    return user, password


def safe_filename(name, default="batch"):
    cleaned = re.sub(r"[^\w\-. ]+", "_", str(name or ""), flags=re.UNICODE).strip(" ._")
    return (cleaned or default)[:80]


def loads_lenient(text):
    """json.loads that tolerates junk (e.g. PHP warnings) before the JSON body."""
    try:
        return json.loads(text)
    except ValueError:
        starts = [i for i in (text.find("{"), text.find("[")) if i != -1]
        if not starts:
            raise
        return json.loads(text[min(starts):])


def userid_from_token(token):
    """Best effort: some Appx tokens are JWTs carrying the user id. Falls back to ''."""
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload))
        inner = data.get("data", data) if isinstance(data, dict) else {}
        for key in ("id", "userid", "user_id", "userId"):
            if inner.get(key):
                return str(inner[key])
    except Exception:
        pass
    return ""


def normalize_host(api):
    """'https://foo.classx.co.in/' -> 'foo.classx.co.in'"""
    api = (api or "").strip()
    api = re.sub(r"^https?://", "", api)
    return api.strip("/ ")


async def get_json(session, url, headers):
    """GET a JSON endpoint with aiohttp; returns {} on any failure."""
    try:
        async with session.get(url, headers=headers) as response:
            if response.status != 200:
                return {}
            return loads_lenient(await response.text())
    except Exception:
        return {}


async def reply_chunks(message, text, limit=4000):
    """reply_text that splits long text on line boundaries."""
    chunk = ""
    for line in text.split("\n"):
        if len(chunk) + len(line) + 1 > limit and chunk:
            await message.reply_text(chunk)
            chunk = ""
        chunk += line + "\n"
    if chunk.strip():
        await message.reply_text(chunk)


APPX_LOGIN_HEADERS = {
    "Auth-Key": "appxapi",
    "User-Id": "-2",
    "Authorization": "",
    "User_app_category": "",
    "Language": "en",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept-Encoding": "gzip, deflate",
    "User-Agent": "okhttp/4.9.1",
}
