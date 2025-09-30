import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import asyncio
import wavelink
from lavalink_nodes import LAVALINK_NODES

load_dotenv()

intents = discord.Intents.default()
intents.guilds = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Bot is ready! Logged in as {bot.user}')
    print(f'Bot ID: {bot.user.id}')
    
    print('Connecting to Lavalink nodes...')
    for node_config in LAVALINK_NODES:
        try:
            node = wavelink.Node(**node_config)
            await wavelink.Pool.connect(client=bot, nodes=[node])
            print(f'✅ Connected to Lavalink node: {node_config["identifier"]}')
            break
        except Exception as e:
            print(f'❌ Failed to connect to {node_config["identifier"]}: {e}')
    
    print('Syncing slash commands...')
    try:
        synced = await bot.tree.sync()
        print(f'Synced {len(synced)} slash commands')
    except Exception as e:
        print(f'Failed to sync commands: {e}')
    print('-----------------------------------')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="music"))


async def load_cogs():
    cogs = [
        'cogs.music'
    ]
    
    for cog in cogs:
        try:
            await bot.load_extension(cog)
            print(f'Loaded {cog}')
        except Exception as e:
            print(f'Failed to load {cog}: {e}')

async def main():
    async with bot:
        await load_cogs()
        token = os.getenv('DISCORD_TOKEN')
        if not token:
            print("ERROR: DISCORD_TOKEN not found in environment variables!")
            print("Please add your Discord bot token to the Secrets.")
            return
        await bot.start(token)

if __name__ == '__main__':
    asyncio.run(main())
