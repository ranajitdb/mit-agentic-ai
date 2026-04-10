import os
import asyncio
from google import genai
from google.genai import types
from dotenv import load_dotenv
import discord

# Load environment variables from a .env file so secrets are not hard-coded.
load_dotenv()

# Discord bot token used to authenticate the bot.
DISCORD_TOKEN = os.getenv('TOKEN')

# Gemini API key loaded from environment variables to keep it secure.
gemini_client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

async def call_gemini_expert(prompt: str):
    """Send a prompt to Gemini and return the generated text response."""
    try:
        response = await gemini_client.aio.models.generate_content(
            model='gemini-2.5-flash-lite',
            contents=prompt,
            config=types.GenerateContentConfig(
                # The assistant should behave like a general knowledge expert.
                system_instruction='You are an expert in general knowledge.',
                temperature=0.7,
                max_output_tokens=500,
            )
        )

        # Return the text output from the model.
        return response.text

    except Exception as e:
        # Log API errors and return None when generation fails.
        print(f'API Error: {e}')
        return None

# Configure Discord intents to allow reading message content.
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    # Called when the bot successfully connects to Discord.
    print('We have logged in as {0.user}'.format(client))

@client.event
async def on_message(message):
    # Ignore messages sent by the bot itself to avoid feedback loops.
    if message.author == client.user:
        return

    # Simple hello command for testing connectivity.
    if message.content.startswith('$hello'):
        await message.channel.send('Hello!')
        return

    # Question command triggers Gemini to generate a response.
    if message.content.startswith('$question'):
        print(f'Message: {message.content}')

        # Extract the user's question text after the command prefix.
        message_content = message.content.split('$question', 1)[1].strip()
        print(f'Question: {message_content}')

        # Query Gemini asynchronously and relay the answer back to Discord.
        response = await call_gemini_expert(message_content)
        print(f'Assistant: {response}')
        print('---')

        await message.channel.send(response)

# Start the Discord bot using the provided token.
client.run(DISCORD_TOKEN)




