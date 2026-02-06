import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import logging
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('QuizBot')

# Load environment variables
load_dotenv()

class QuizBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.guilds = True
        
        super().__init__(
            command_prefix='!',  # Fallback prefix
            intents=intents,
            help_command=None
        )
        
        self.start_time = datetime.utcnow()
    
    async def setup_hook(self):
        """Load all cogs"""
        logger.info("Loading cogs...")
        
        cogs = [
            'cogs.quiz',
            'cogs.dm_system',
            'cogs.general'
        ]
        
        for cog in cogs:
            try:
                await self.load_extension(cog)
                logger.info(f"✓ Loaded {cog}")
            except Exception as e:
                logger.error(f"✗ Failed to load {cog}: {e}")
        
        # Sync slash commands globally AND to all guilds
        try:
            # Sync globally (takes up to 1 hour)
            synced = await self.tree.sync()
            logger.info(f"✓ Synced {len(synced)} slash commands globally")
            
            # Sync to each guild immediately (instant)
            for guild in self.guilds:
                try:
                    await self.tree.sync(guild=guild)
                    logger.info(f"✓ Synced commands to guild: {guild.name}")
                except Exception as e:
                    logger.error(f"✗ Failed to sync to {guild.name}: {e}")
                    
        except Exception as e:
            logger.error(f"Failed to sync commands: {e}")
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f"Logged in as {self.user.name} (ID: {self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guilds")
        logger.info(f"Serving {len(self.users)} users")
        logger.info("Bot is ready!")
        
        # Set status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.playing,
                name="/quiz | /dm | /help"
            )
        )
    
    async def on_command_error(self, ctx, error):
        """Global error handler"""
        if isinstance(error, commands.CommandNotFound):
            return
        
        logger.error(f"Error in command: {error}", exc_info=error)
    
    async def on_guild_join(self, guild):
        """Sync commands when bot joins a new server"""
        logger.info(f"Joined new guild: {guild.name} ({guild.id})")
        try:
            await self.tree.sync(guild=guild)
            logger.info(f"✓ Synced commands to {guild.name}")
        except Exception as e:
            logger.error(f"Failed to sync to {guild.name}: {e}")

def main():
    """Run the bot"""
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        logger.error("No Discord token found in environment variables!")
        logger.error("Please create a .env file with DISCORD_TOKEN=your_token_here")
        return
    
    bot = QuizBot()
    
    try:
        bot.run(token, log_handler=None)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=e)

if __name__ == '__main__':
    main()
