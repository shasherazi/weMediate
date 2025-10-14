import asyncio
import os
import threading

import discord
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import test_connection
from app.routers import deals
from app.services.discord_service import discord_service

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(deals.router)
test_connection()


@app.get("/")
def read_root():
    return {"Hello": "World"}


intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # Needed to fetch members
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"We have logged in as {client.user}")
    discord_service.client = client
    discord_service.set_discord_loop(asyncio.get_event_loop())  # Pass the Discord loop


DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")


def run_discord_bot():
    if DISCORD_BOT_TOKEN:
        client.run(DISCORD_BOT_TOKEN)
    else:
        print("No DISCORD_BOT_TOKEN found")


if DISCORD_BOT_TOKEN:
    discord_thread = threading.Thread(target=run_discord_bot, daemon=True)
    discord_thread.start()
