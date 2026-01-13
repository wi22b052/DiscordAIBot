# bot.py
import logging
import discord
from discord.ext import commands
from config import DISCORD_TOKEN, OPENAI_API_KEY, ADMIN_USER_ID
import database
import ai_utils
from typing import List


# Einfaches Logging, damit du siehst, was passiert
logging.basicConfig(level=logging.INFO)

# Intents festlegen (message_content True ist praktisch für spätere Befehle)
intents = discord.Intents.default()
intents.message_content = True

# Bot-Instanz
bot = commands.Bot(command_prefix="!", intents=intents)

def getTags():
    pass

def getCountries():
    pass

def getMessages():
    pass

def answerQuestion():
    pass

@bot.event
async def on_ready():
    logging.info(f"Eingeloggt als {bot.user} (ID: {bot.user.id})")
    logging.info("Bot ist bereit.")

@bot.event
async def on_message(message: discord.Message):
    # Bot soll nicht auf seine eigenen Nachrichten reagieren
    if message.author == bot.user:
        return

    # Prüfen, ob der Channel mit "rp" anfängt
    if message.channel.name.startswith("rp"):
        timestamp = message.created_at.isoformat()
        sender = str(message.author)
        content = message.content

        logging.info(f"[RP] {timestamp} | {sender}: {content}")
        country = str(await ai_utils.defineCountry(message))
        logging.info(country)

        tags = await ai_utils.defineTags(message, country)

        database.insert_message(
            country=country,
            inhalt=content,
            timestamp=timestamp,
            tags=tags
        )

    elif message.channel.name.startswith("ai") and message.content.startswith("#ai"):
        timestamp = message.created_at.isoformat()
        sender = str(message.author)
        query = message.content[len("#ai"):].strip()

        logging.info(f"[AI-Query] {timestamp} | {sender}: {query}")

        all_messages = database.get_messages()

        # 2. AI entscheidet, welche Nachrichten relevant sind
        relevant_messages = await ai_utils.select_relevant_messages(query, all_messages)

        # 3. AI generiert Antwort
        answer = await ai_utils.answer_query(query, relevant_messages)

        # 4. Antwort an Discord senden
        await message.channel.send(answer)

    elif message.content.startswith("#sql"):
        if message.author.id != ADMIN_USER_ID:
            await message.channel.send("❌ Du bist nicht berechtigt, SQL-Abfragen auszuführen.")
            return

        sql_query = message.content[len("#sql"):].strip()
        logging.info(f"[SQL] {message.author} führt aus: {sql_query}")

        result = database.execute_sql(sql_query)

        # Ergebnis formatieren
        if len(result) > 0:
            # Limit auf z.B. 10 Zeilen, um Channel nicht zu fluten
            preview = result[:10]
            msg_text = "```json\n" + str(preview) + ("\n..." if len(result) > 10 else "") + "\n```"
        else:
            msg_text = "✅ Query ausgeführt, keine Ergebnisse."

        await message.channel.send(msg_text)

    # WICHTIG: Weiterleitung an commands-Handler
    await bot.process_commands(message)

if __name__ == "__main__":
    # Startet den Bot – Token kommt aus deiner config.py
    database.init_db()
    bot.run(DISCORD_TOKEN)
