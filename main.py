import os
# pyrefly: ignore [missing-import]
import discord
import random
from discord.ext import commands
import praw
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Intents (Required for discord.py 2.0+)
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# Bot setup using subclass pattern
class N0VA(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix='-',
            intents=intents,
            help_command=None,
        )

    async def on_ready(self):
        print(f'{self.user} is Online')
        await self.change_presence(
            status=discord.Status.idle,
            activity=discord.Game('-help | GL1TCH#7055')
        )

bot = N0VA()

# Reddit setup (credentials loaded from .env)
reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    username=os.getenv("REDDIT_USERNAME"),
    password=os.getenv("REDDIT_PASSWORD"),
    user_agent="N0VA"
)
subreddits = ['shitposting', 'comedyheaven', 'memes', 'wholesomememes']


# ── COMMANDS ──────────────────────────────────────────────────────────────────

@bot.command(name="help")
async def help_cmd(ctx):
    embed = discord.Embed(
        title='Bot Commands',
        description='Here are all working commands for N0VA bot\nUnder development by GL1TCH#7055',
        color=discord.Colour.teal()
    )
    embed.set_thumbnail(url='https://media.discordapp.net/attachments/902097803092819979/1025095492587229194/unknown.png?width=618&height=618')
    embed.add_field(name='`-help`', value='List all commands', inline=False)
    embed.add_field(name='`-hi`, `-nova`', value='The bot interacts with text', inline=False)
    embed.add_field(name='`-motivate @user`', value='Brightens the day of a mentioned user :)', inline=False)
    embed.add_field(name='`-meme`', value='Returns a meme from r/memes', inline=False)
    embed.add_field(name='`-av [@user]`', value='Shows avatar of a user (defaults to you)', inline=False)
    embed.add_field(name='`-steam <game name>`', value='Look up a game on Steam', inline=False)
    embed.add_field(name='Other abilities', value='Message edit logs, Reaction logs, Member join alerts', inline=False)
    await ctx.send(embed=embed)


@bot.command()
@commands.is_owner()
async def say(ctx, *, message: str):
    """Owner only: make the bot say something."""
    await ctx.message.delete()
    await ctx.send(message)


@bot.command()
async def meme(ctx):
    """Fetch a top meme from a random subreddit."""
    subreddit = reddit.subreddit(random.choice(subreddits))
    top_posts = list(subreddit.top(time_filter='day', limit=10))
    if not top_posts:
        await ctx.send("Couldn't fetch a meme right now, try again later.")
        return
    post = random.choice(top_posts)
    embed = discord.Embed(title=post.title, url=post.url)
    embed.set_image(url=post.url)
    await ctx.send(embed=embed)


@bot.command()
async def hi(ctx):
    await ctx.send(f'Hello {ctx.author.mention}')


@bot.command()
async def nova(ctx):
    await ctx.send('\U0001F449 (ﾟヮﾟ) \U0001F449')


@bot.command()
async def motivate(ctx, member: discord.Member = None):
    target = member.mention if member else ctx.author.mention
    await ctx.send(f' {target} \U0001F602')


@bot.command()
async def av(ctx, *, member: discord.Member = None):
    """Show the avatar of a user (defaults to yourself)."""
    member = member or ctx.author
    embed = discord.Embed(title=f"{member.name}#{member.discriminator}")
    embed.set_image(url=member.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command()
async def steam(ctx, *, game_name: str):
    """Look up a game on Steam."""
    r = requests.get(f'https://store.steampowered.com/api/storesearch?term={game_name}')
    result = r.json()
    if result.get("total", 0) == 0:
        await ctx.send(f"Sorry, no results found for **{game_name}**.")
        return
    item = result["items"][0]
    price_info = item.get("price_overview")
    price = f"${price_info['final'] / 100:.2f}" if price_info else "Free / N/A"
    release = item.get("release_date", {}).get("date", "Unknown")
    app_url = f"https://store.steampowered.com/app/{item['id']}"
    embed = discord.Embed(title=item["name"], url=app_url, color=0x1b2838)
    if item.get("header_image"):
        embed.set_thumbnail(url=item["header_image"])
    embed.add_field(name="Release Date", value=release)
    embed.add_field(name="Price", value=price)
    await ctx.send(embed=embed)


# ── EVENTS ────────────────────────────────────────────────────────────────────

LOG_CHANNEL_ID = 1026516608061026345

@bot.event
async def on_message_edit(before, after):
    if before.author == bot.user:
        return
    channel = bot.get_channel(LOG_CHANNEL_ID)
    if channel:
        await channel.send(
            f'**{before.author}** edited a message.\n'
            f'**Before:** *{before.content}*\n'
            f'**After:** *{after.content}*'
        )


@bot.event
async def on_reaction_add(reaction, user):
    if user == bot.user:
        return
    channel = bot.get_channel(LOG_CHANNEL_ID)
    if channel:
        await channel.send(f'**{user}** reacted with {reaction.emoji}')


@bot.event
async def on_member_join(member):
    dest = member.guild.system_channel or bot.get_channel(LOG_CHANNEL_ID)
    if dest:
        await dest.send(f'Welcome {member.mention} to **{member.guild.name}**!')


if __name__ == '__main__':
    bot.run(os.getenv("DISCORD_TOKEN"))
