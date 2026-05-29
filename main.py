import discord
from discord.ext import commands
from discord.ui import Button, View
import datetime
import os

log_channel_id = None

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=">", intents=intents)


@bot.event
async def on_ready():
    print(f"{bot.user} is online!")


@bot.command()
async def ping(ctx):
    await ctx.send("pong")


@bot.command()
@commands.has_permissions(administrator=True)
async def log(ctx, channel: discord.TextChannel):
    global log_channel_id

    log_channel_id = channel.id

    embed = discord.Embed(
        title="Logs Configured",
        description=f"Logs will now be sent to {channel.mention}",
        color=0x2b2d31
    )

    await ctx.send(embed=embed)


@bot.command()
@commands.has_permissions(moderate_members=True)
async def warn(ctx, member: discord.Member, *, reason="No reason provided"):

    embed = discord.Embed(
        title="Member Warned",
        description=f"{member.mention} has been warned",
        color=0xffcc00
    )

    embed.add_field(name="Moderator", value=ctx.author.mention)
    embed.add_field(name="Reason", value=reason)

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="No reason provided"):

    await member.kick(reason=reason)

    embed = discord.Embed(
        title="Member Kicked",
        description=f"{member.mention} was kicked",
        color=0xff0000
    )

    embed.add_field(name="Moderator", value=ctx.author.mention)
    embed.add_field(name="Reason", value=reason)

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="No reason provided"):

    await member.ban(reason=reason)

    embed = discord.Embed(
        title="Member Banned",
        description=f"{member.mention} was banned",
        color=0xff0000
    )

    embed.add_field(name="Moderator", value=ctx.author.mention)
    embed.add_field(name="Reason", value=reason)

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(moderate_members=True)
async def timeout(ctx, member: discord.Member, minutes: int, *, reason="No reason provided"):

    duration = datetime.timedelta(minutes=minutes)

    await member.timeout(duration, reason=reason)

    embed = discord.Embed(
        title="Member Timed Out",
        description=f"{member.mention} was timed out",
        color=0xffaa00
    )

    embed.add_field(name="Moderator", value=ctx.author.mention)
    embed.add_field(name="Duration", value=f"{minutes} minutes")
    embed.add_field(name="Reason", value=reason)

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def purge(ctx, amount: int):

    await ctx.channel.purge(limit=amount + 1)

    embed = discord.Embed(
        title="Messages Purged",
        description=f"Deleted {amount} messages",
        color=0x2b2d31
    )

    embed.add_field(name="Moderator", value=ctx.author.mention)

    msg = await ctx.send(embed=embed)
    await msg.delete(delay=3)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx):

    await ctx.channel.set_permissions(
        ctx.guild.default_role,
        send_messages=False
    )

    embed = discord.Embed(
        title="Channel Locked",
        description=f"{ctx.channel.mention} has been locked",
        color=0x2b2d31
    )

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):

    await ctx.channel.set_permissions(
        ctx.guild.default_role,
        send_messages=True
    )

    embed = discord.Embed(
        title="Channel Unlocked",
        description=f"{ctx.channel.mention} has been unlocked",
        color=0x2b2d31
    )

    await ctx.send(embed=embed)

    if log_channel_id:
        log_channel = bot.get_channel(log_channel_id)
        await log_channel.send(embed=embed)

afk_users = {}


@bot.command()
async def afk(ctx, *, reason="AFK"):

    afk_users[ctx.author.id] = reason

    embed = discord.Embed(
        description=f"{ctx.author.mention}: **You're now AFK with the status:** {reason}",
        color=0x2b2d31
    )

    await ctx.send(embed=embed)


@bot.event
async def on_message(message):

    if message.author.bot:
        return

    if message.author.id in afk_users:
        del afk_users[message.author.id]

        embed = discord.Embed(
            description=f"Welcome back {message.author.mention}, your AFK status has been removed.",
            color=0x2b2d31
        )

        await message.channel.send(embed=embed)

    for user in message.mentions:

        if user.id in afk_users:

            embed = discord.Embed(
                description=f"{user.mention} is currently AFK: **{afk_users[user.id]}**",
                color=0x2b2d31
            )

            await message.channel.send(embed=embed)

    await bot.process_commands(message)

bot.run(os.getenv("TOKEN"))
