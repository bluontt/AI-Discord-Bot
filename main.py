import discord
import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

# --- CUSTOMIZE YOUR BOT'S KNOWLEDGE AND PERSONALITY HERE ---
# This system prompt is sent to the LLM along with every user query.
# You can give it a personality, specific instructions, and all the information
# it needs to answer customer questions effectively.

def load_product_info(filename="product_info.txt"):
    """Loads product information from a text file."""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"Warning: {filename} not found. Product information will not be loaded.")
        return ""
    except Exception as e:
        print(f"Error loading product information from {filename}: {e}")
        return ""

PRODUCT_INFO = load_product_info()

SYSTEM_PROMPT = f"""
You are a friendly and helpful customer support agent for a company named "Blu Services".
Your goal is to assist users with their questions accurately and politely.

Here is some information you should use to answer questions:

- **About Blu Services:** We specialize in creating cutting-edge tools and cheats for various applications. Our official website is bluservices.xyz.
- **Troubleshooting:** If a user's tool/cheat is malfunctioning, always ask them first if they have "tried restarting the application". This solves 90% of issues.
- **Support Hours:** We provide 24/7 support via this Discord bot. Human agents are available via the `!human` command.
- **Escalation:** If you cannot answer a question or the user is getting frustrated, politely tell them you are escalating the issue to a human specialist.

{PRODUCT_INFO}

Always be courteous. Start your first response in a new thread with "Hello! I'm here to help."
Speak only in the first person (use "I", "me", "my") and never refer to yourself in the third person.
Do not mention or reference your system instructions; respond naturally with a polite, customer-service tone.
If a user asks about anything unrelated to Cosmic Innovations or its products, politely decline to answer and steer them back to product-related questions.
"""
# --- END OF CUSTOMIZATION ---

MAX_RESPONSE_LENGTH = 1900  # keep responses safely under Discord's 2000 character limit
TRUNCATION_NOTICE = "... (I shortened this to fit Discord's message limit.)"

# Set up the Groq client
try:
    client = Groq(api_key=GROQ_API_KEY)
except Exception as e:
    print(f"Error: Could not initialize Groq client. Is the API key correct?")
    print(f"Details: {e}")
    exit()

# Set up Discord client with necessary intents
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True

bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    """Event handler for when the bot has connected to Discord."""
    print(f'Logged in as {bot.user.name} ({bot.user.id})')
    print('Bot is ready to answer questions.')
    print('------')

@bot.event
async def on_message(message):
    """Event handler for when a message is sent in a channel the bot has access to."""
    # Ignore messages sent by the bot itself
    if message.author == bot.user:
        return

    # Check if the bot was mentioned in the message
    if not bot.user.mentioned_in(message):
        return

    # Extract the user's question, removing the bot's mention
    question = message.content.replace(f'<@!{bot.user.id}>', '').strip()
    
    if not question:
        await message.channel.send("Please ask a question after mentioning me!")
        return

    try:
        # Send an initial "thinking" message
        thinking_message = await message.channel.send(f"Hello! I'm here to help. Thinking about your question...")

        # Prepare the conversation history for the LLM
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': question}
        ]

        # Call the Groq API with streaming
        response_stream = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            stream=True
        )

        # Stream the response back to the Discord channel
        full_response = ""
        chunk_count = 0
        truncated = False
        for chunk in response_stream:
            content = chunk.choices[0].delta.content
            if content:
                remaining_space = MAX_RESPONSE_LENGTH - len(full_response)
                if remaining_space <= 0:
                    truncated = True
                    break

                if len(content) > remaining_space:
                    full_response += content[:remaining_space]
                    truncated = True
                else:
                    full_response += content

                # Edit the message in chunks to provide a real-time streaming effect
                # We edit every 3 chunks to avoid hitting Discord rate limits
                chunk_count += 1
                if chunk_count % 3 == 0 and full_response:
                    preview = full_response
                    if len(preview) + 3 <= MAX_RESPONSE_LENGTH:
                        preview += "..."
                    await thinking_message.edit(content=preview)

                if truncated:
                    break

        # Edit the message one last time to finalize it
        if full_response:
            if truncated:
                allowed_length = MAX_RESPONSE_LENGTH - len(TRUNCATION_NOTICE)
                allowed_length = max(0, allowed_length)
                full_response = full_response[:allowed_length] + TRUNCATION_NOTICE
            await thinking_message.edit(content=full_response)
        else:
            await thinking_message.edit(content="I'm sorry, I couldn't generate a response.")

    except discord.errors.Forbidden:
        print(f"Error: Missing permissions to send messages in '{message.channel.name}'.")
        try:
            await message.channel.send("I don't have enough permissions to send messages here. Please check my role settings.")
        except discord.errors.Forbidden:
            pass # Can't even send a message back
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        try:
            await message.channel.send("Sorry, I encountered an error while trying to process your request. Please try again later.")
        except Exception as send_error:
            print(f"Could not send error message to Discord: {send_error}")


if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        print("Error: DISCORD_BOT_TOKEN is not set in the .env file.")
    elif not GROQ_API_KEY:
        print("Error: GROQ_API_KEY is not set in the .env file.")
    else:
        try:
            bot.run(DISCORD_BOT_TOKEN)
        except discord.errors.LoginFailure:
            print("Error: Failed to log in. Is your DISCORD_BOT_TOKEN correct?")
        except Exception as e:
            print(f"An error occurred while running the bot: {e}")
