# Discord AI Customer Support Bot

This is a Python-based Discord bot designed to serve as a 24/7 customer support agent for your business. Powered by the Groq API, it provides fast, AI-driven responses to user queries, leveraging customizable product information to deliver efficient and accurate assistance.

## Features

*   **AI-Powered Responses:** Utilizes the Groq API for rapid and intelligent conversation generation.
*   **Customizable Knowledge Base:** Easily define your bot's personality and provide product-specific information through a configurable system prompt and a dedicated `product_info.txt` file.
*   **Discord Integration:** Seamlessly integrates with Discord, listening for mentions and streaming AI responses directly into channels.
*   **Easy Setup:** Simple configuration using environment variables for API keys and bot tokens.

## Setup Instructions

Follow these steps to get your Discord AI Customer Support Bot up and running:

### Prerequisites

*   **Python 3.8+:** Ensure you have Python installed on your system.
*   **Discord Bot Token:** Create a new application and bot in the [Discord Developer Portal](https://discord.com/developers/applications). Make sure to enable the `Message Content Intent` under your bot's settings.
*   **Groq API Key:** Obtain an API key from the [Groq Console](https://console.groq.com/).

### Installation

1.  **Clone the repository** (if you haven't already):
    ```bash
    git clone https://github.com/your-username/your-repo-name.git
    cd your-repo-name
    ```
    *(Replace `your-username` and `your-repo-name` with your actual GitHub details once pushed)*

2.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    .\venv\Scripts\activate # On Windows
    source venv/bin/activate # On macOS/Linux
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Configuration

Create a file named `.env` in the root directory of your project and add the following:

```
DISCORD_BOT_TOKEN="YOUR_DISCORD_BOT_TOKEN_HERE"
GROQ_API_KEY="YOUR_GROQ_API_KEY_HERE"
GROQ_MODEL="llama-3.1-8b-instant" # Optional: You can change the Groq model if desired.
```

*   Replace `"YOUR_DISCORD_BOT_TOKEN_HERE"` with your actual Discord bot token.
*   Replace `"YOUR_GROQ_API_KEY_HERE"` with your actual Groq API key.
*   The `GROQ_MODEL` is optional; `llama-3.1-8b-instant` is used by default if not specified.

## Customization

### `main.py`

You can heavily customize the bot's personality and general instructions by editing the `SYSTEM_PROMPT` variable within `main.py`. This prompt is sent to the AI with every user query.

### `product_info.txt`

This file is crucial for providing the AI with specific knowledge about your products, services, FAQs, and troubleshooting guides. Edit this file to include all relevant information that your bot should use to answer customer questions. The more detailed and clear this information is, the better your bot will perform.

## Usage

Once the bot is running, invite it to your Discord server. To interact with the bot, simply mention it in any channel it has access to, followed by your question:

```
@YourBotName What are your support hours?
```

The bot will then process your question and stream its AI-generated response.

## Troubleshooting

If the bot isn't responding or working as expected:
*   Check your `.env` file for correct API keys and tokens.
*   Ensure the `Message Content Intent` is enabled in your Discord bot settings.
*   Check the console for any error messages.
*   Make sure the bot has the necessary permissions in the Discord channels.