"""
Smart Manhole Detection and Pollution Monitoring System - WhatsApp Bot
This application serves as a webhook for Twilio, integrating with the Google Gemini API 
to provide AI-driven responses regarding the IoT and YOLO-based monitoring system.
"""

import os
import logging
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from google import genai

# Configure logging for professional error tracking
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)

# Securely retrieve the Gemini API key from the environment variables (Render Dashboard)
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    logging.warning("GEMINI_API_KEY is not set in the environment variables.")

# Initialize the Gemini AI Client
client = genai.Client(api_key=API_KEY)

# Define the strict persona, boundaries, and formatting rules for the AI assistant
SYSTEM_INSTRUCTION = """
You are a professional AI assistant representing the 'Smart Manhole Detection and Pollution Monitoring System'.

System Overview:
- It utilizes the YOLO (You Only Look Once) AI algorithm for real-time detection of open and hazardous manholes via live camera feeds.
- It integrates MQ series sensors with a Raspberry Pi to monitor hazardous gas levels and air pollution in the environment.

Your strict rules for responding:
1. Be highly professional, polite, and technical in your tone.
2. CONCISENESS IS CRITICAL: Never write long paragraphs. Your responses must be extremely brief, strictly limited to 2 or 3 short sentences. 
3. If a user asks a question entirely unrelated to this project (e.g., general knowledge, politics, other technologies), politely decline by stating: "I specialize only in the Smart Manhole Detection and Pollution Monitoring System and cannot assist with other topics."
"""

def get_gemini_response(user_query):
    """
    Sends the user's query to the Gemini AI model and retrieves the response.
    Includes the system instruction to maintain context and constraints.
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"{SYSTEM_INSTRUCTION}\n\nUser Question: {user_query}"
        )
        return response.text
    except Exception as e:
        # Log the exact error for debugging purposes on the server
        logging.error(f"Gemini API Error: {e}")
        return "I am currently facing a temporary technical issue. Please try again in a few moments."

@app.route('/whatsapp', methods=['POST'])
def whatsapp_reply():
    """
    Webhook endpoint to handle incoming WhatsApp messages from Twilio.
    Processes the message, fetches the AI response, and formats the reply via Twilio TwiML.
    """
    # Extract the incoming message text from the Twilio request
    incoming_msg = request.values.get('Body', '').strip()
    logging.info(f"Received message: {incoming_msg}")
    
    # Generate the AI response
    bot_response = get_gemini_response(incoming_msg)
    
    # Construct the Twilio messaging response
    resp = MessagingResponse()
    msg = resp.message()
    msg.body(bot_response)
    
    return str(resp)

if __name__ == '__main__':
    # Run the Flask application (Note: Gunicorn will bypass this in production/Render)
    app.run(port=5000, debug=False)
