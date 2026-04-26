import discord
from discord.ext import commands
import aiohttp
import asyncio
import json

# ========================================
# 👇 PASTE YOUR NEW TOKEN HERE (after resetting it!)
# ========================================
BOT_TOKEN = 'MTQ5Nzc0MTM5MzE0NDA1Mzc3MA.GtWMIW.gTjok04A5nQtbGlbynQ693UiKkUK4euGrzaJEc'
COOKIE = ''  # Your Beaming.cool cookie if needed

# ========================================

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(command_prefix='/', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ Bot is ONLINE!')
    print(f'Logged in as {bot.user.name}')
    print(f'Bot ID: {bot.user.id}')
    print('-' * 30)

@bot.command(name='stats')
async def stats(ctx):
    """Check your Beaming.cool statistics"""
    
    await ctx.typing()
    discord_id = str(ctx.author.id)
    
    try:
        # Build URL
        url = f'https://beaming.cool/api/dash/leaderboard.php?discord_id={discord_id}'
        
        # Headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json'
        }
        if COOKIE:
            headers['Cookie'] = COOKIE
        
        # Make API request
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                else:
                    data = {'error': f'HTTP {response.status}'}
        
        # Create embed
        embed = discord.Embed(
            title='📊 Beaming.cool Statistics',
            color=0x5865F2,
            timestamp=ctx.message.created_at
        )
        embed.set_author(name=ctx.author.name, icon_url=ctx.author.display_avatar.url)
        embed.set_footer(text='Connected to Beaming.cool')
        
        # Check response
        if not data or len(data) == 0:
            embed.description = '❌ No stats found. Make sure your Discord account is connected to Beaming.cool!'
            embed.color = 0xFF0000
        elif data.get('error'):
            embed.description = f'❌ Error: {data.get("message", "Account not connected")}'
            embed.color = 0xFF0000
        else:
            # Add all stats from API
            has_fields = False
            for key, value in data.items():
                if value is not None and not isinstance(value, (dict, list)):
                    display_name = key.replace('_', ' ').upper()
                    embed.add_field(name=f'📌 {display_name}', value=f'`{value}`', inline=True)
                    has_fields = True
            
            if not has_fields:
                embed.description = 'No statistics available for your account.'
        
        await ctx.reply(embed=embed)
        
    except asyncio.TimeoutError:
        embed = discord.Embed(
            title='❌ Timeout Error',
            description='The request took too long. Please try again.',
            color=0xFF0000
        )
        await ctx.reply(embed=embed)
        
    except Exception as e:
        print(f'Error: {e}')
        embed = discord.Embed(
            title='❌ Error',
            description=f'Failed to fetch stats: {str(e)[:100]}',
            color=0xFF0000
        )
        await ctx.reply(embed=embed)

@bot.command(name='ping')
async def ping(ctx):
    """Test if bot is working"""
    await ctx.reply(f'🏓 Pong! Latency: {round(bot.latency * 1000)}ms')

# Run the bot
if __name__ == '__main__':
    bot.run(BOT_TOKEN)