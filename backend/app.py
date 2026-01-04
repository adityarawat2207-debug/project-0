from flask import Flask, request, jsonify, session
from flask_cors import CORS
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import re
import os

app = Flask(__name__)

# Configure CORS from an environment variable for production flexibility.
CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:8000')
CORS(app, supports_credentials=True, origins=CORS_ORIGINS.split(','))

# Set a secret key for sessions from an environment variable.
app.secret_key = os.environ.get('SECRET_KEY', 'a-secure-dev-secret-key')

# Load the pre-trained model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")

# Initialize the sentiment analyzer
sid = SentimentIntensityAnalyzer()

# Predefined responses for core features
meditation_response = (
    "Of course. Here is a guided meditation that might help you relax: "
    "https://www.youtube.com/watch?v=O-6f5wQXSu8"
)
crisis_support_response = (
    "It sounds like you're going through a difficult time. Please know that there are "
    "people who want to support you. Here are some resources that can help:\n"
    "- National Suicide Prevention Lifeline: 988\n"
    "- Crisis Text Line: Text HOME to 741741\n"
    "- The Trevor Project: 1-866-488-7386"
)

MAX_HISTORY_TURNS = 5 # Keep the last 5 turns (user + bot)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message')

    # Keyword-based feature detection
    if re.search(r'\b(meditate|meditation)\b', user_message, re.IGNORECASE):
        return jsonify({'response': meditation_response})

    if re.search(r'\b(help|crisis|support)\b', user_message, re.IGNORECASE):
        return jsonify({'response': crisis_support_response})

    # Sentiment analysis
    sentiment_scores = sid.polarity_scores(user_message)
    sentiment = "neutral"
    if sentiment_scores['compound'] > 0.5:
        sentiment = "positive"
    elif sentiment_scores['compound'] < -0.5:
        sentiment = "negative"

    # Manage conversation history in the session
    # The history is stored as a list of lists (token IDs)
    chat_history_ids_list = session.get('chat_history', [])

    # Convert the list of lists back to a tensor for the model
    if chat_history_ids_list:
        chat_history_tensor = torch.cat([torch.tensor(ids) for ids in chat_history_ids_list], dim=-1)
    else:
        chat_history_tensor = None

    # Encode the user's new input
    new_user_input_ids = tokenizer.encode(user_message + tokenizer.eos_token, return_tensors='pt')

    # Append the new user input to the history tensor
    bot_input_ids = torch.cat([chat_history_tensor, new_user_input_ids], dim=-1) if chat_history_tensor is not None else new_user_input_ids

    # Generate a response
    generated_ids = model.generate(
        bot_input_ids,
        max_length=1000,
        pad_token_id=tokenizer.eos_token_id
    )

    # Decode the response
    bot_response = tokenizer.decode(generated_ids[:, bot_input_ids.shape[-1]:][0], skip_special_tokens=True)

    # Update the history list with the new user input and bot response
    chat_history_ids_list.append(new_user_input_ids.tolist())

    # We need to get the bot's response IDs from the generated output
    bot_response_ids = generated_ids[:, bot_input_ids.shape[-1]:]
    chat_history_ids_list.append(bot_response_ids.tolist())

    # Truncate the history to the last N turns
    if len(chat_history_ids_list) > MAX_HISTORY_TURNS * 2:
        chat_history_ids_list = chat_history_ids_list[-(MAX_HISTORY_TURNS * 2):]

    # Store the updated list of lists back in the session
    session['chat_history'] = chat_history_ids_list

    # Format the final response
    bot_response_with_sentiment = f"({sentiment.capitalize()}) {bot_response}"

    return jsonify({'response': bot_response_with_sentiment})

# The __main__ block is for local development and should not be used for production.
if __name__ == '__main__':
    app.run(debug=True, port=5000)
