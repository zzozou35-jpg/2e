import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
import platform

class General(commands.Cog):
    """General utility commands"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name='sync')
    @commands.is_owner()
    async def sync_commands(self, ctx):
        """Manually sync slash commands (Owner only)"""
        msg = await ctx.send("🔄 Syncing slash commands...")
        
        try:
            # Sync globally
            synced = await self.bot.tree.sync()
            
            # Sync to current guild
            await self.bot.tree.sync(guild=ctx.guild)
            
            await msg.edit(content=f"✅ Synced {len(synced)} slash commands!\n"
                                  f"Commands should appear immediately in this server.\n"
                                  f"Global sync may take up to 1 hour.")
        except Exception as e:
            await msg.edit(content=f"❌ Error syncing: {e}")
    
    @app_commands.command(name="help", description="Show all available commands")
    async def help_cmd(self, interaction: discord.Interaction):
        """Show help message"""
        embed = discord.Embed(
            title="🤖 Bot Commands",
            description="Here are all the available slash commands:",
            color=discord.Color.blue()
        )
        
        # Quiz Commands
        quiz_cmds = """
        `/quiz <language>` - Start a gaming quiz (English or Arabic)
        `/answer <option>` - Answer the current quiz question
        `/quizstop` - Stop your current quiz
        `/leaderboard` - View quiz leaderboard
        """
        embed.add_field(name="🎮 Quiz Commands", value=quiz_cmds, inline=False)
        
        # DM Commands
        dm_cmds = """
        `/dm <user> <message>` - Send a DM to a user (Admin only)
        `/dmembed <user> <title> <description>` - Send custom embed DM (Admin only)
        `/dmall <message>` - Send DM to all members (Admin only)
        `/dmhistory [limit]` - View DM history (Admin only)
        `/dmstats` - View DM statistics (Admin only)
        """
        embed.add_field(name="📬 DM Commands", value=dm_cmds, inline=False)
        
        # Utility Commands
        util_cmds = """
        `/help` - Show this help message
        `/ping` - Check bot latency
        `/info` - Bot information
        `/serverinfo` - Server information
        `/userinfo [user]` - User information
        """
        embed.add_field(name="🔧 Utility Commands", value=util_cmds, inline=False)
        
        embed.set_footer(text=f"Requested by {interaction.user}", icon_url=interaction.user.display_avatar.url)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="ping", description="Check bot latency")
    async def ping(self, interaction: discord.Interaction):
        """Check bot ping"""
        latency = round(self.bot.latency * 1000)
        
        embed = discord.Embed(
            title="🏓 Pong!",
            description=f"Bot Latency: **{latency}ms**",
            color=discord.Color.green() if latency < 100 else discord.Color.orange()
        )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="info", description="Bot information")
    async def info(self, interaction: discord.Interaction):
        """Show bot info"""
        # Calculate uptime
        uptime = datetime.utcnow() - self.bot.start_time
        hours, remainder = divmod(int(uptime.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        days, hours = divmod(hours, 24)
        
        embed = discord.Embed(
            title="🤖 Bot Information",
            color=discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        
        embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        
        embed.add_field(name="Bot Name", value=self.bot.user.name, inline=True)
        embed.add_field(name="Bot ID", value=self.bot.user.id, inline=True)
        embed.add_field(name="Servers", value=len(self.bot.guilds), inline=True)
        
        embed.add_field(name="Users", value=len(self.bot.users), inline=True)
        embed.add_field(name="Commands", value=len(self.bot.tree.get_commands()), inline=True)
        embed.add_field(
            name="Uptime",
            value=f"{days}d {hours}h {minutes}m {seconds}s",
            inline=True
        )
        
        embed.add_field(name="Python Version", value=platform.python_version(), inline=True)
        embed.add_field(name="Discord.py Version", value=discord.__version__, inline=True)
        embed.add_field(name="Latency", value=f"{round(self.bot.latency * 1000)}ms", inline=True)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="serverinfo", description="Get server information")
    async def serverinfo(self, interaction: discord.Interaction):
        """Show server info"""
        guild = interaction.guild
        
        embed = discord.Embed(
            title=f"📊 {guild.name}",
            color=discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        # Basic info
        embed.add_field(name="Server ID", value=guild.id, inline=True)
        embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
        embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
        
        # Member info
        total_members = guild.member_count
        bots = len([m for m in guild.members if m.bot])
        humans = total_members - bots
        
        embed.add_field(name="Total Members", value=total_members, inline=True)
        embed.add_field(name="Humans", value=humans, inline=True)
        embed.add_field(name="Bots", value=bots, inline=True)
        
        # Channel info
        text_channels = len(guild.text_channels)
        voice_channels = len(guild.voice_channels)
        categories = len(guild.categories)
        
        embed.add_field(name="Text Channels", value=text_channels, inline=True)
        embed.add_field(name="Voice Channels", value=voice_channels, inline=True)
        embed.add_field(name="Categories", value=categories, inline=True)
        
        # Other info
        embed.add_field(name="Roles", value=len(guild.roles), inline=True)
        embed.add_field(name="Emojis", value=len(guild.emojis), inline=True)
        embed.add_field(name="Boost Level", value=f"Level {guild.premium_tier}", inline=True)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="userinfo", description="Get user information")
    @app_commands.describe(user="The user to get info about (leave empty for yourself)")
    async def userinfo(self, interaction: discord.Interaction, user: discord.Member = None):
        """Show user info"""
        user = user or interaction.user
        
        embed = discord.Embed(
            title=f"👤 {user}",
            color=user.color if user.color != discord.Color.default() else discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        
        embed.set_thumbnail(url=user.display_avatar.url)
        
        # Basic info
        embed.add_field(name="User ID", value=user.id, inline=True)
        embed.add_field(name="Nickname", value=user.nick or "None", inline=True)
        embed.add_field(name="Bot", value="Yes" if user.bot else "No", inline=True)
        
        # Dates
        embed.add_field(
            name="Account Created",
            value=user.created_at.strftime("%Y-%m-%d %H:%M"),
            inline=True
        )
        embed.add_field(
            name="Joined Server",
            value=user.joined_at.strftime("%Y-%m-%d %H:%M") if user.joined_at else "Unknown",
            inline=True
        )
        
        # Status
        status_map = {
            discord.Status.online: "🟢 Online",
            discord.Status.idle: "🟡 Idle",
            discord.Status.dnd: "🔴 Do Not Disturb",
            discord.Status.offline: "⚫ Offline"
        }
        embed.add_field(name="Status", value=status_map.get(user.status, "Unknown"), inline=True)
        
        # Roles
        if len(user.roles) > 1:
            roles = [role.mention for role in user.roles[1:]][:10]  # Exclude @everyone, show max 10
            embed.add_field(name=f"Roles ({len(user.roles)-1})", value=" ".join(roles), inline=False)
        
        # Top role
        embed.add_field(name="Top Role", value=user.top_role.mention, inline=True)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="avatar", description="Get a user's avatar")
    @app_commands.describe(user="The user to get avatar from (leave empty for yourself)")
    async def avatar(self, interaction: discord.Interaction, user: discord.Member = None):
        """Show user avatar"""
        user = user or interaction.user
        
        embed = discord.Embed(
            title=f"🖼️ {user}'s Avatar",
            color=discord.Color.blue()
        )
        embed.set_image(url=user.display_avatar.url)
        embed.add_field(
            name="Download",
            value=f"[Click here]({user.display_avatar.url})",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="invite", description="Get the bot invite link")
    async def invite(self, interaction: discord.Interaction):
        """Get bot invite link"""
        # Generate invite link
        permissions = discord.Permissions(
            send_messages=True,
            embed_links=True,
            attach_files=True,
            read_message_history=True,
            add_reactions=True,
            use_slash_commands=True
        )
        
        invite_url = discord.utils.oauth_url(
            self.bot.user.id,
            permissions=permissions,
            scopes=["bot", "applications.commands"]
        )
        
        embed = discord.Embed(
            title="🔗 Invite Bot",
            description=f"[Click here to invite me to your server!]({invite_url})",
            color=discord.Color.blue()
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(General(bot))
