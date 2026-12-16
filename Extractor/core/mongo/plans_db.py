import datetime

from motor.motor_asyncio import AsyncIOMotorClient as MongoCli

from config import MONGO_URL

mongo = MongoCli(MONGO_URL)
db = mongo.premium.premium_db

# Mongo stores naive datetimes in UTC; everything here treats them that way.


def utcnow():
    return datetime.datetime.utcnow()


async def add_premium(user_id, expire_date):
    await db.update_one({"_id": user_id}, {"$set": {"expire_date": expire_date}}, upsert=True)


async def remove_premium(user_id):
    await db.delete_one({"_id": user_id})


async def check_premium(user_id):
    return await db.find_one({"_id": user_id})


async def is_premium(user_id):
    """True only for a non-expired plan. Expired plans are cleaned up."""
    data = await db.find_one({"_id": user_id})
    if not data or not data.get("expire_date"):
        return False
    if data["expire_date"] <= utcnow():
        await db.delete_one({"_id": user_id})
        return False
    return True


async def premium_users():
    now = utcnow()
    return [d["_id"] async for d in db.find({"expire_date": {"$gt": now}})]
