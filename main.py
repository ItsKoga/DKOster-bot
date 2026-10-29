import asyncio
import logging
import os
import sys
import traceback

import certifi

# python.org-Builds auf macOS haben keine CA-Zertifikate -> certifi-Bundle verwenden
os.environ.setdefault("SSL_CERT_FILE", certifi.where())

import discord
from discord.ext import commands
from dotenv import load_dotenv

import system
import log_helper

load_dotenv()
log = log_helper.create("Main")

# py-cord warnt bei blockierten Heartbeats / hängendem Gateway ("can't keep up") -> sichtbar machen
os.makedirs("logs", exist_ok=True)
_discord_handler = logging.FileHandler("logs/discord.log", encoding="utf8")
_discord_handler.setFormatter(logging.Formatter("[%(asctime)s] [discord/%(levelname)s] %(message)s", datefmt="%d-%m-%Y %H:%M:%S"))
logging.getLogger("discord").setLevel(logging.WARNING)
logging.getLogger("discord").addHandler(_discord_handler)


class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(intents=discord.Intents.all())
        self.db: system.SQLiteCacheDB | None = None


bot = MyBot()


@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="Oster event"), status=discord.Status.online)
    log("Bot ist Online!", "SUCCESS")


@bot.event
async def on_error(event, *args, **kwargs):
    # py-cord gibt Fehler in Listenern sonst nur auf stderr aus
    log(f"Fehler in {event}:\n{traceback.format_exc()}", "ERROR")


async def main():
    # der Bot wird beim Import erstellt, bevor asyncio.run() den Loop startet -> `async with` hängt den Bot
    # (Heartbeats, Autocomplete, Futures) an den laufenden Loop
    async with bot:
        await run()


async def run():
    token = os.getenv("TOKEN")
    if not token:
        log("TOKEN fehlt in der .env", "CRITICAL")
        sys.exit(1)

    # 1) DB starten (VOR bot.start / also bevor der Bot online geht)
    log("Initialisiere Database-Handler (SQLite + Cache)...", "SYSTEM")
    bot.db = system.SQLiteCacheDB(bot, db_path="data.db")
    await bot.db.start()
    system.Database.set_handler(bot.db)
    log("Database-Handler gestartet & Cache geladen.", "SUCCESS")

    # 2) Cogs laden (VOR connect/login)
    log("Lade Cogs...", "SYSTEM")
    for filename in os.listdir("cogs"):
        if filename.endswith(".py"):
            log(f"{filename} wird geladen!")
            try:
                # Viele py-cord Versionen: load_extension ist async
                bot.load_extension(f"cogs.{filename[:-3]}")
            except Exception as e:
                log(f"Beim Laden von {filename} ist ein Fehler aufgetreten: {e}", "CRITICAL")
    log("Alle Cogs wurden geladen!", "SUCCESS")
    log(f"Geladene Extensions: {', '.join(bot.extensions) or '-'}", "DEBUG")

    # 3) Bot starten (ersetzt bot.run)
    log("Starte Bot...", "SYSTEM")

    try:
        await bot.start(token)
    finally:
        # garantiertes Shutdown-Cleanup (CTRL+C, Crash, etc.)
        log("Fahre herunter...", "SYSTEM")
        if bot.db:
            log("Shutdown: Flush + DB close...", "DEBUG")
            await bot.db.close()
            log("Database geschlossen", "DEBUG")
        await bot.close()
        log("Bot gestoppt", "DEBUG")
        log("Bot wurde sauber beendet.", "SUCCESS")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
