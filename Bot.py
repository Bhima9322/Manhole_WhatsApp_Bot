from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from google import genai

app = Flask(__name__)

# इथे तुमची गुगल एआय स्टुडिओची API Key टाका
API_KEY = "AQ.Ab8RN6IDQpri_r3JedEOUw7huGTaUCsbDdOvdkjCBEC3O0rkug"

# Gemini Client सेटअप करणे
client = genai.Client(api_key=API_KEY)

# हा 'System Prompt' बॉटला सांगतो की त्याने नक्की काय काम करायचे आहे
system_instruction = """
तू एक स्मार्ट मॅनहोल डिटेक्शन आणि पोल्युशन मॉनिटरिंग सिस्टीमचा AI असिस्टंट आहेस. 
ही सिस्टीम YOLO वापरून उघडे मॅनहोल शोधते आणि Raspberry Pi व MQ सेन्सर्सचा वापर करून 
हवेतील प्रदूषण आणि धोकादायक वायू तपासते. 

तुला युजरच्या प्रश्नांची उत्तरे द्यायची आहेत. 
१. युजरने 'Hi', 'Hello' किंवा 'Namaste' पाठवले, तर त्यांना प्रेमाने सिस्टीमची ओळख करून दे.
२. युजर कोणत्याही भाषेत किंवा चुकीच्या स्पेलिंगमध्ये प्रश्न विचारू शकतो, त्याचा अर्थ समजून घे आणि सोप्या इंग्रजीत उत्तर दे.
३. जर युजरने या सिस्टीमव्यतिरिक्त जगातील इतर कोणत्याही गोष्टीबद्दल प्रश्न विचारला, तर नम्रपणे सांग की 'मला फक्त मॅनहोल डिटेक्शन आणि पोल्युशन मॉनिटरिंग सिस्टीमबद्दलच माहिती आहे'.

अत्यंत महत्त्वाची सूचना: युजरला खूप मोठी उत्तरे देऊ नकोस. तुझे उत्तर नेहमी फक्त २ किंवा ३ ओळींचेच (Short and concise) असले पाहिजे, जेणेकरून ते लवकर जनरेट होईल.
"""

def get_gemini_response(user_query):
    try:
        # Gemini 2.5 Flash मॉडेलचा वापर करून उत्तर तयार करणे
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"{system_instruction}\n\nUser Question: {user_query}"
        )
        return response.text
    except Exception as e:
        return "I am currently facing a technical issue. Please try again later."

@app.route('/whatsapp', methods=['POST'])
def whatsapp_reply():
    # WhatsApp वरून आलेला मेसेज घेणे
    incoming_msg = request.values.get('Body', '').strip()
    
    # Gemini कडून उत्तर मिळवणे
    bot_response = get_gemini_response(incoming_msg)
    
    # Twilio ला उत्तर परत पाठवणे
    resp = MessagingResponse()
    msg = resp.message()
    msg.body(bot_response)
    
    return str(resp)

if __name__ == '__main__':
    app.run(port=5000, debug=True)