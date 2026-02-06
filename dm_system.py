import discord
from discord import app_commands
from discord.ext import commands
import json
from pathlib import Path
from datetime import datetime

class DMSystem(commands.Cog):
    """Send DMs to users from the bot"""
    
    def __init__(self, bot):
        self.bot = bot
        self.dm_history = self.load_dm_history()
    
    def load_dm_history(self):
        """Load DM history"""
        history_file = Path('data/dm_history.json')
        
        if history_file.exists():
            with open(history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_dm_history(self):
        """Save DM history"""
        Path('data').mkdir(exist_ok=True)
        with open('data/dm_history.json', 'w', encoding='utf-8') as f:
            json.dump(self.dm_history, f, ensure_ascii=False, indent=4)
    
    @app_commands.command(name="dm", description="Send a DM to a user")
    @app_commands.describe(
        user="The user to send a message to",
        message="The message to send"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def send_dm(self, interaction: discord.Interaction, user: discord.Member, message: str):
        """Send a DM to a user"""
        try:
            # Create embed for DM
            embed = discord.Embed(
                title="📬 Message from Server",
                description=message,
                color=discord.Color.blue(),
                timestamp=datetime.utcnow()
            )
            embed.set_footer(
                text=f"From: {interaction.guild.name}",
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )
            
            # Try to send DM
            await user.send(embed=embed)
            
            # Log the DM
            self.dm_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "sender_id": interaction.user.id,
                "sender_name": str(interaction.user),
                "recipient_id": user.id,
                "recipient_name": str(user),
                "guild_id": interaction.guild.id,
                "guild_name": interaction.guild.name,
                "message": message
            })
            self.save_dm_history()
            
            # Confirm to sender
            await interaction.response.send_message(
                f"✅ DM sent successfully to {user.mention}!",
                ephemeral=True
            )
            
        except discord.Forbidden:
            await interaction.response.send_message(
                f"❌ Cannot send DM to {user.mention}. They may have DMs disabled or have blocked the bot.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Error sending DM: {str(e)}",
                ephemeral=True
            )
    
    @app_commands.command(name="dmembed", description="Send a custom embed DM to a user")
    @app_commands.describe(
        user="The user to send a message to",
        title="Embed title",
        description="Embed description",
        color="Embed color (red, blue, green, gold, purple)"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def send_dm_embed(
        self, 
        interaction: discord.Interaction, 
        user: discord.Member, 
        title: str,
        description: str,
        color: str = "blue"
    ):
        """Send a custom embed DM"""
        # Parse color
        color_map = {
            "red": discord.Color.red(),
            "blue": discord.Color.blue(),
            "green": discord.Color.green(),
            "gold": discord.Color.gold(),
            "purple": discord.Color.purple(),
            "orange": discord.Color.orange()
        }
        
        embed_color = color_map.get(color.lower(), discord.Color.blue())
        
        try:
            embed = discord.Embed(
                title=title,
                description=description,
                color=embed_color,
                timestamp=datetime.utcnow()
            )
            embed.set_footer(
                text=f"From: {interaction.guild.name}",
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )
            
            await user.send(embed=embed)
            
            # Log the DM
            self.dm_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "sender_id": interaction.user.id,
                "sender_name": str(interaction.user),
                "recipient_id": user.id,
                "recipient_name": str(user),
                "guild_id": interaction.guild.id,
                "guild_name": interaction.guild.name,
                "message": f"[EMBED] {title}: {description}",
                "type": "embed"
            })
            self.save_dm_history()
            
            await interaction.response.send_message(
                f"✅ Custom embed DM sent to {user.mention}!",
                ephemeral=True
            )
            
        except discord.Forbidden:
            await interaction.response.send_message(
                f"❌ Cannot send DM to {user.mention}. They may have DMs disabled.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Error: {str(e)}",
                ephemeral=True
            )
    
    @app_commands.command(name="dmall", description="Send a DM to all server members (Use carefully!)")
    @app_commands.describe(message="The message to send to all members")
    @app_commands.checks.has_permissions(administrator=True)
    async def dm_all(self, interaction: discord.Interaction, message: str):
        """Send DM to all server members"""
        await interaction.response.defer(ephemeral=True)
        
        embed = discord.Embed(
            title="📢 Server Announcement",
            description=message,
            color=discord.Color.gold(),
            timestamp=datetime.utcnow()
        )
        embed.set_footer(
            text=f"From: {interaction.guild.name}",
            icon_url=interaction.guild.icon.url if interaction.guild.icon else None
        )
        
        success = 0
        failed = 0
        
        for member in interaction.guild.members:
            if member.bot:
                continue
            
            try:
                await member.send(embed=embed)
                success += 1
                
                # Log each DM
                self.dm_history.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "sender_id": interaction.user.id,
                    "sender_name": str(interaction.user),
                    "recipient_id": member.id,
                    "recipient_name": str(member),
                    "guild_id": interaction.guild.id,
                    "guild_name": interaction.guild.name,
                    "message": message,
                    "type": "mass_dm"
                })
                
            except:
                failed += 1
        
        self.save_dm_history()
        
        await interaction.followup.send(
            f"✅ Mass DM complete!\n"
            f"✉️ Sent: {success}\n"
            f"❌ Failed: {failed}",
            ephemeral=True
        )
    
    @app_commands.command(name="dmhistory", description="View recent DM history")
    @app_commands.describe(limit="Number of recent DMs to show (default: 10)")
    @app_commands.checks.has_permissions(administrator=True)
    async def dm_history_cmd(self, interaction: discord.Interaction, limit: int = 10):
        """View DM history"""
        if not self.dm_history:
            await interaction.response.send_message("📭 No DM history yet!", ephemeral=True)
            return
        
        # Get recent DMs
        recent = self.dm_history[-limit:]
        recent.reverse()
        
        embed = discord.Embed(
            title="📬 Recent DM History",
            description=f"Showing last {len(recent)} DMs",
            color=discord.Color.blue()
        )
        
        for dm in recent[:10]:  # Show max 10
            timestamp = datetime.fromisoformat(dm['timestamp']).strftime('%Y-%m-%d %H:%M')
            dm_type = dm.get('type', 'normal')
            type_emoji = "📢" if dm_type == "mass_dm" else "📬"
            
            embed.add_field(
                name=f"{type_emoji} {timestamp}",
                value=f"From: {dm['sender_name']}\nTo: {dm['recipient_name']}\nMessage: {dm['message'][:100]}",
                inline=False
            )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="dmstats", description="View DM statistics")
    @app_commands.checks.has_permissions(administrator=True)
    async def dm_stats(self, interaction: discord.Interaction):
        """View DM statistics"""
        if not self.dm_history:
            await interaction.response.send_message("📭 No DM history yet!", ephemeral=True)
            return
        
        total_dms = len(self.dm_history)
        
        # Count by sender
        sender_counts = {}
        for dm in self.dm_history:
            sender = dm['sender_name']
            sender_counts[sender] = sender_counts.get(sender, 0) + 1
        
        # Sort senders
        top_senders = sorted(sender_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        embed = discord.Embed(
            title="📊 DM Statistics",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="Total DMs Sent", value=f"📬 {total_dms}", inline=False)
        
        if top_senders:
            top_text = "\n".join([f"{i+1}. {name}: {count} DMs" for i, (name, count) in enumerate(top_senders)])
            embed.add_field(name="Top Senders", value=top_text, inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(DMSystem(bot))
