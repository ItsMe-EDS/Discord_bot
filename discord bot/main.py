import discord
from discord.ext import commands
from discord import Embed
from discord.ui import Button, View
from discord import app_commands
import os
from dotenv import load_dotenv
import json

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# File to save user clip data
DATA_FILE = "clip_data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

clip_data = load_data()

# Platforms List
PLATFORMS = ["TikTok", "YouTube", "Instagram", "Facebook"]

# --- Clip Submit Command ---
@bot.tree.command(name="submit_clip", description="📤 Submit a clip's views from a platform")
@app_commands.describe(platform="Platform where the clip was posted", views="Number of views the clip received")
@app_commands.choices(platform=[
    app_commands.Choice(name="TikTok", value="TikTok"),
    app_commands.Choice(name="YouTube", value="YouTube"),
    app_commands.Choice(name="Instagram", value="Instagram"),
    app_commands.Choice(name="Facebook", value="Facebook"),
])
async def submit_clip(interaction: discord.Interaction, platform: app_commands.Choice[str], views: int):
    if views < 0:
        await interaction.response.send_message("❌ Views must be a positive number.", ephemeral=True)
        return

    user_id = str(interaction.user.id)
    user_stats = clip_data.get(user_id, {
        "clips": 0,
        "total_views": 0,
        "platforms": {p: 0 for p in PLATFORMS}
    })

    user_stats["clips"] += 1
    user_stats["total_views"] += views
    user_stats["platforms"][platform.value] += views

    clip_data[user_id] = user_stats
    save_data(clip_data)

    await interaction.response.send_message(
        f"✅ Recorded {views} views on {platform.value} for your clip!",
        ephemeral=True
    )

# --- Profile Command ---
@bot.tree.command(name="profile", description="📊 View your clipping stats")
async def profile(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    stats = clip_data.get(user_id, {
        "clips": 0,
        "total_views": 0,
        "platforms": {p: 0 for p in PLATFORMS}
    })

    embed = Embed(title=f"{interaction.user.display_name}'s Clipping Profile", color=discord.Color.green())
    embed.add_field(name="🎬 Total Clips", value=str(stats["clips"]), inline=False)
    embed.add_field(name="👁️ Total Views", value=str(stats["total_views"]), inline=False)

    platform_stats = "\n".join([f"{p}: {stats['platforms'].get(p, 0)} views" for p in PLATFORMS])
    embed.add_field(name="📱 Views by Platform", value=platform_stats, inline=False)

    await interaction.response.send_message(embed=embed, ephemeral=True)

# --- Welcome DM on Join ---
class ClippingView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ClippingButton())

class ClippingButton(Button):
    def __init__(self):
        super().__init__(label="Start Clipping", style=discord.ButtonStyle.primary, custom_id="start_clipping")

    async def callback(self, interaction: discord.Interaction):
        role_name = "🎬・Clipper"
        role = discord.utils.get(interaction.guild.roles, name=role_name)

        if role:
            if role not in interaction.user.roles:
                await interaction.user.add_roles(role)
                await interaction.response.send_message(f"✅ You’ve been given the **{role.name}** role!", ephemeral=True)
            else:
                await interaction.response.send_message("⚠️ You already have the Clipper role.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Clipper role not found. Please contact an admin.", ephemeral=True)

@bot.event
async def on_member_join(member):
    try:
        embed = Embed(
            title="Alpha Trader Firm x Virality",
            description=(
                "**Welcome to the server! 🎉**\n\n"
                "**Rules:**\n"
                "• Demographics: 40% Tier 1\n"
                "• Platforms: TikTok, Instagram, and YouTube\n"
                "• Content: Clipping Content\n\n"
                "**Payrate:**\n"
                "• $2000 USD per Million Views\n"
                "• $3000 Campaign Budget\n"
                "• 1000 Minimum Views\n\n"
                "Click the button below to start your journey 👇"
            ),
            color=discord.Color.purple()
        )
        embed.set_thumbnail(url="logo.png") 

        view = ClippingView()
        await member.send(embed=embed, view=view)
    except discord.Forbidden:
        print(f"Could not DM {member.name}. DMs might be closed.")

# --- Manual /start_clipping Command ---
@bot.tree.command(name="start_clipping", description="📢 Post the clipping campaign message")
async def start_clipping(interaction: discord.Interaction):
    embed = Embed(
        title="Alpha Trader Firm x Virality",
        description=(
            "**Rules:**\n"
            "• Demographics: 40% Tier 1\n"
            "• Platforms: TikTok, Instagram, and YouTube\n"
            "• Content: Clipping Content\n\n"
            "**Payrate:**\n"
            "• $2000 USD per Million Views\n"
            "• $3000 Campaign Budget\n"
            "• 1000 Minimum Views\n\n"
            "Click the button down below to join the opportunity 👇"
        ),
        color=discord.Color.purple()
    )
    embed.set_thumbnail(url="https://yourlogo.url/logo.png")  # Replace with actual image/logo URL
    view = ClippingView()
    await interaction.response.send_message(embed=embed, view=view)

# --- Help Command ---
@bot.tree.command(name="commands", description="📘 Show all bot commands")
async def commands_list(interaction: discord.Interaction):
    embed = Embed(title="🤖 Bot Commands", color=discord.Color.blurple())
    embed.add_field(name="/submit_clip", value="Submit your clip's platform and views.", inline=False)
    embed.add_field(name="/profile", value="View your total clips and views.", inline=False)
    embed.add_field(name="/start_clipping", value="Post the clipping campaign message.", inline=False)
    embed.add_field(name="/commands", value="Show this help message.", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

# --- Bot Ready ---
@bot.event
async def on_ready():
    print(f"✅ Bot is online: {bot.user}")
    await bot.tree.sync()

bot.run(TOKEN)
