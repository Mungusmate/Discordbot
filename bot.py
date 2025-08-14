import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from collections import Counter
import asyncio

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
print(f"Token: {TOKEN}")  # Debug token

# Configure the allowed channel ID here (replace with your channel ID)
ALLOWED_CHANNEL_ID = 1397300616103202888  # Replace with the actual channel ID

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.reactions = True  # Enable reaction intent for handling reactions
print(f"Intents enabled: members={intents.members}, message_content={intents.message_content}, reactions={intents.reactions}")  # Debug intents
bot = commands.Bot(command_prefix='!', intents=intents)

# Questions: 2 categories, 4 questions for A Perfect Weekend, 5 for Skills & Talents
questions = {
    "A Perfect Weekend": [
        {"q": "A perfect weekend is...?", "options": ["A) Wandering woodland paths with a flask of tea & an old book", "B) Dancing barefoot under moonlight, writing poetry on napkins", "C) Rallying friends for a spontaneous quest or fiery debate", "D) Sitting by a quiet lake, journaling & watching the rain"]},
        {"q": "You're known for your...?", "options": ["A) Steady presence & thoughtful advice", "B) Wild imagination & creative spirit", "C) Protective streak & unstoppable energy", "D) Empathy & ability to make others feel seen"]},
        {"q": "In group projects, you’re the one who...?", "options": ["A) Plans everything out & keeps people on track", "B) Throws out wild ideas & gets everyone laughing", "C) Takes charge & pushes the team to victory", "D) Checks in with everyone’s feelings & fixes conflicts"]},
        {"q": "Which setting calls to you...?", "options": ["A) An ancient forest filled with secrets & songbirds", "B) A cliffside at dawn, wind tugging at your sleeves", "C) A roaring bonfire on a stormy night", "D) A tranquil lake under a soft grey sky"]}
    ],
    "Fantasy Story is...": [
        {"q": "Your ideal role in a fantasy story is...?", "options": ["A) The wise druid with knowledge of old ways", "B) The rogue with charm, wit & a thousand tales", "C) The knight who rushes headfirst into danger", "D) The healer who saves lives with quiet magic"]},
        {"q": "You’re most motivated by...?", "options": ["A) Purpose & long-term vision", "B) Freedom & creative expression", "C) Passion & the thrill of challenge", "D) Compassion & the desire to help others"]},
        {"q": "The tool you'd carry on a quest...?", "options": ["A) A weathered map & journal", "B) A charm pouch & a silver flute", "C) A blazing torch & sword", "D) A vial of enchanted water & a charm for safe passage"]},
        {"q": "When conflict arises, you...?", "options": ["A) Try to understand all sides before stepping in", "B) Distract everyone with a joke or clever deflection", "C) Stand your ground & fight for what you believe in", "D) Try to soothe tensions & bring people back together"]},
        {"q": "What calls to you in moments of stillness...?", "options": ["A) The rustle of leaves and ancient whispers in the trees", "B) A flicker of a dream you can’t quite name, full of stars and longing", "C) The steady thrum of your heartbeat, daring you to act", "D) The hush of water lapping at the shore, where peace feels like memory"]}
    ]
}

# Role mapping with display names
role_map = {
    "A": {"id": "wardeiniaid-y-goedwig-🦌", "display": "Warden of the Forest 🦌"},
    "B": {"id": "gweledyddion-yr-awyr-🧚‍♀️", "display": "Visionary of the Skies 🧚‍♀️"},
    "C": {"id": "gwarchodwyr-y-ddraig-🐉", "display": "Guardian of the Dragon 🐉"},
    "D": {"id": "ceidwaid-y-llyn-🧜🏼‍♀️", "display": "Keeper of the Lake 🧜🏼‍♀️"}
}

# Reaction emojis (using regional indicators)
reaction_map = {
    "🅰️": "A",  # U+1F170
    "🅱️": "B",  # U+1F171
    "🇨": "C",   # U+1F1E8 (regional indicator C)
    "🇩": "D"    # U+1F1E9 (regional indicator D)
}

@bot.event
async def on_ready():
    print(f'{bot.user} is online!')

@bot.command(name='test')
async def test_command(ctx):
    print(f"Received !test command from {ctx.author}")
    embed = discord.Embed(title="Test Command", description="This command works!", color=discord.Color.green())
    await ctx.send(embed=embed)

@bot.command(name='guild')
async def start_quiz(ctx):
    print(f"Received !guild command from {ctx.author} in channel {ctx.channel.id}")  # Debug command
    member = ctx.author

    # Check if the command is in the allowed channel
    if ctx.channel.id != ALLOWED_CHANNEL_ID:
        await ctx.send(f"{member.mention}, The !guild command can only be used in <#{ALLOWED_CHANNEL_ID}>.")  # Mention the allowed channel
        print(f"{ctx.author} tried !guild in invalid channel {ctx.channel.id}")
        return

    # Check if user has any quiz role
    quiz_roles = [discord.utils.get(ctx.guild.roles, name=role["id"]) for role in role_map.values()]
    has_quiz_role = any(role in member.roles for role in quiz_roles if role)

    if has_quiz_role:
        embed = discord.Embed(
            title="Guild Denied",
            description="You've already taken the guild and have a role! Contact an admin to retake it.",
            color=discord.Color.red()
        )
        await member.send(embed=embed)
        print(f"{ctx.author} denied guild: already has a role")  # Debug
        return

    # Welcome embed
    welcome_embed = discord.Embed(
        title="Embark on Your Guild! 🌿✨",
        description="Welcome, traveler! Answer the following questions by reacting with 🅰️, 🅱️, 🇨, or 🇩. You have 60 seconds per question.",
        color=discord.Color.green()
    )
    welcome_embed.set_footer(text="Let the journey begin!")
    try:
        await member.send(embed=welcome_embed)
        print(f"Sent guild start message to {member}")  # Debug
    except discord.errors.Forbidden:
        await ctx.send(f"{member.mention}, I can't DM you! Please enable DMs from server members.")
        print(f"Failed to DM {member}: Forbidden")
        return

    answers = []
    total_questions = sum(len(qs) for qs in questions.values())  # 9 questions
    question_number = 0

    for category, qs in questions.items():
        # Category embed
        category_embed = discord.Embed(
            title=f"{category}",
            description=f"Explore {category.lower()} with these questions.",
            color=discord.Color.green()
        )
        await member.send(embed=category_embed)

        for q in qs:
            question_number += 1
            # Question embed with options on separate lines
            question_embed = discord.Embed(
                title=f"Question {question_number}/{total_questions}",
                description=q["q"],
                color=discord.Color.green()
            )
            # Use pre-defined options on separate lines
            options_text = "\n".join(q["options"])
            question_embed.add_field(
                name="Options",
                value=options_text,
                inline=False
            )
            question_embed.set_footer(text="React with 🅰️, 🅱️, 🇨, or 🇩")
            try:
                message = await member.send(embed=question_embed)
                print(f"Sent question {question_number}/{total_questions} to {member}")  # Debug
                # Add reaction options with detailed logging
                for emoji in reaction_map.keys():
                    try:
                        await message.add_reaction(emoji)
                        print(f"Successfully added reaction {emoji} to question {question_number}")
                    except discord.errors.HTTPException as e:
                        print(f"Failed to add reaction {emoji} to question {question_number}: {e}")
                        await ctx.send(f"{member.mention}, Failed to add reaction {emoji}. Error: {e}")
                    except discord.errors.Forbidden as e:
                        print(f"Permission denied adding reaction {emoji} to question {question_number}: {e}")
                        await ctx.send(f"{member.mention}, I lack permission to add reaction {emoji}. Check bot roles.")

                def check(reaction, user):
                    return user == member and str(reaction.emoji) in reaction_map and reaction.message.id == message.id

                try:
                    reaction, user = await bot.wait_for('reaction_add', check=check, timeout=60.0)
                    answer = reaction_map[str(reaction.emoji)]
                    answers.append(answer)
                    print(f"{member} answered question {question_number} with {answer}")  # Debug
                    # Skip reaction removal/clearing in DMs due to permission issues
                    if not isinstance(message.channel, discord.DMChannel):
                        await message.remove_reaction(reaction.emoji, user)
                        await message.clear_reactions()
                except asyncio.TimeoutError:
                    timeout_embed = discord.Embed(
                        title="Timeout",
                        description="Time's up! Skipping this question.",
                        color=discord.Color.orange()
                    )
                    await member.send(embed=timeout_embed)
                    answers.append(None)
                    # Skip clearing reactions in DMs
                    if not isinstance(message.channel, discord.DMChannel):
                        await message.clear_reactions()
                except discord.errors.Forbidden as e:
                    print(f"Failed to manage reactions for {member} (DM limitation): {e}")
                    # Proceed without clearing reactions in DMs
                except Exception as e:
                    print(f"Unexpected error during reaction wait for {member}: {e}")
                    await ctx.send(f"{member.mention}, An error occurred. Contact an admin.")
                    return
            except discord.errors.Forbidden as e:
                await ctx.send(f"{member.mention}, I can't DM you! Please enable DMs from server members. Error: {e}")
                print(f"Failed to DM {member} for question: {e}")
                return

    valid_answers = [a for a in answers if a is not None]
    if not valid_answers:
        cancel_embed = discord.Embed(
            title="Guild Canceled",
            description="No valid answers provided. Guild canceled.",
            color=discord.Color.red()
        )
        await member.send(embed=cancel_embed)
        return

    most_common = Counter(valid_answers).most_common(1)[0][0]
    role_info = role_map.get(most_common, {"id": "Default Role", "display": "Default Role"})
    role = discord.utils.get(ctx.guild.roles, name=role_info["id"])

    if role:
        await member.add_roles(role)
        result_embed = discord.Embed(
            title="Guild Complete! 🎉",
            description=f"You've been assigned the '{role_info['display']}' role.",
            color=discord.Color.green()
        )
        result_embed.set_footer(text="Thank you for completing the Guild!")
        await member.send(embed=result_embed)
        print(f"Assigned {role_info['id']} to {member}")  # Debug
    else:
        error_embed = discord.Embed(
            title="Error",
            description=f"Role '{role_info['display']}' not found. Contact server admin.",
            color=discord.Color.red()
        )
        await member.send(embed=error_embed)
        print(f"Role {role_info['id']} not found for {member}")  # Debug

bot.run(TOKEN)