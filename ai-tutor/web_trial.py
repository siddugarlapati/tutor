#!/usr/bin/env python3
"""
Simple web interface for AI Tutor trial
Run this and open http://localhost:5000 in your browser
"""

from flask import Flask, render_template_string, request, jsonify
import json
import os

app = Flask(__name__)

# Load chemistry knowledge
chemistry_knowledge = []
conversation_history = []

def load_chemistry_data():
    global chemistry_knowledge
    dataset_path = "../llm/datasets/chemistry_ch1_train_final.jsonl"
    
    if os.path.exists(dataset_path):
        with open(dataset_path, 'r') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if 'messages' in data:
                        for msg in data['messages']:
                            if msg['role'] == 'assistant':
                                chemistry_knowledge.append(msg['content'])
                except:
                    pass
        print(f"✓ Loaded {len(chemistry_knowledge)} chemistry concepts")

def simple_search(query, top_k=3):
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    scored_items = []
    for item in chemistry_knowledge:
        item_lower = item.lower()
        item_words = set(item_lower.split())
        matches = len(query_words & item_words)
        if matches > 0:
            scored_items.append((matches, item))
    
    scored_items.sort(reverse=True, key=lambda x: x[0])
    return [item for _, item in scored_items[:top_k]]

def generate_response(user_message):
    msg_lower = user_message.lower()
    
    # Chemistry-specific responses
    if any(word in msg_lower for word in ['atom', 'atomic']):
        return "An atom is the smallest unit of matter that retains the properties of an element. Think of it like a tiny building block! 🧱\n\nAn atom has:\n- **Nucleus** (center): Contains protons (+) and neutrons (neutral)\n- **Electrons** (-): Orbit around the nucleus\n\nExample: A hydrogen atom has 1 proton and 1 electron. Simple, right?\n\nWhat would you like to know about atoms?"
    
    elif any(word in msg_lower for word in ['element', 'periodic']):
        return "An element is a pure substance made of only one type of atom. 🔬\n\nKey points:\n- Can't be broken down chemically\n- 118 known elements\n- Organized in the periodic table\n\nExamples:\n- Gold (Au) - all gold atoms\n- Oxygen (O) - what we breathe\n- Carbon (C) - basis of life\n\nWhich element interests you?"
    
    elif any(word in msg_lower for word in ['compound', 'molecule']):
        return "A compound is formed when 2+ different elements chemically combine. 🧪\n\nExample: Water (H₂O)\n- 2 hydrogen atoms + 1 oxygen atom\n- Properties different from H and O alone!\n\nKey difference:\n- **Element**: One type of atom (O₂)\n- **Compound**: Different atoms bonded (H₂O)\n\nCan you think of other compounds?"
    
    elif any(word in msg_lower for word in ['matter', 'state']):
        return "Matter is anything with mass that takes up space. Everything around you! 🌍\n\n**Three states:**\n1. **Solid**: Fixed shape (ice)\n2. **Liquid**: Flows (water)\n3. **Gas**: Fills container (steam)\n\nAll made of tiny particles (atoms/molecules) moving at different speeds!\n\nWhat state of matter interests you?"
    
    elif any(word in msg_lower for word in ['bond', 'bonding']):
        return "Chemical bonds hold atoms together! 🔗\n\n**Types:**\n1. **Ionic**: Transfer electrons (Na + Cl → NaCl)\n2. **Covalent**: Share electrons (H + H → H₂)\n3. **Metallic**: Sea of electrons (metals)\n\nThink of it like friendship:\n- Ionic: One gives, one takes\n- Covalent: Both share equally\n\nWhich bond type confuses you?"
    
    elif any(word in msg_lower for word in ['reaction', 'chemical']):
        return "A chemical reaction transforms substances into new ones! ⚗️\n\n**Example:** Burning wood\n- **Reactants**: Wood + Oxygen\n- **Products**: Ash + CO₂ + Water\n\n**Signs of reaction:**\n- Color change\n- Gas bubbles\n- Temperature change\n- Precipitate forms\n\nWhat reaction would you like to explore?"
    
    elif 'hello' in msg_lower or 'hi' in msg_lower:
        return "Hello! 👋 I'm your chemistry tutor for 11th grade.\n\nI can help you with:\n- Atoms and molecules\n- Elements and compounds\n- Chemical bonds\n- States of matter\n- Chemical reactions\n- Periodic table\n\nWhat topic would you like to learn about today?"
    
    elif 'help' in msg_lower:
        return "I'm here to help with 11th grade chemistry! 📚\n\n**Topics I cover:**\n- Basic concepts (atoms, elements, compounds)\n- Chemical bonding\n- States of matter\n- Chemical reactions\n- Periodic table\n- Mole concept\n- Acids and bases\n\n**How to ask:**\n- 'What is an atom?'\n- 'Explain chemical bonding'\n- 'How do reactions work?'\n\nWhat would you like to learn?"
    
    else:
        # Search knowledge base
        context = simple_search(user_message, top_k=2)
        if context:
            return f"Great question! Let me help you understand this.\n\n{context[0][:300]}...\n\nWould you like me to explain this in more detail? Or do you have a specific aspect you'd like to focus on?"
        else:
            return "That's an interesting question! 🤔\n\nCould you rephrase it or give me more context? For example:\n- What topic is this related to?\n- What specifically confuses you?\n- Have you learned about atoms/molecules yet?\n\nThis helps me give you the best explanation!"

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>AI Chemistry Tutor - Trial</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .container {
            width: 90%;
            max-width: 800px;
            height: 90vh;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 20px 20px 0 0;
            text-align: center;
        }
        .header h1 { font-size: 24px; margin-bottom: 5px; }
        .header p { font-size: 14px; opacity: 0.9; }
        .chat-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            animation: fadeIn 0.3s;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .message.user { justify-content: flex-end; }
        .message.bot { justify-content: flex-start; }
        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 18px;
            word-wrap: break-word;
            white-space: pre-wrap;
        }
        .message.user .message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message.bot .message-content {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .input-area {
            padding: 20px;
            background: white;
            border-radius: 0 0 20px 20px;
            border-top: 1px solid #eee;
        }
        .input-form {
            display: flex;
            gap: 10px;
        }
        #messageInput {
            flex: 1;
            padding: 12px 16px;
            border: 2px solid #eee;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s;
        }
        #messageInput:focus {
            border-color: #667eea;
        }
        #sendButton {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: bold;
            transition: transform 0.2s;
        }
        #sendButton:hover {
            transform: scale(1.05);
        }
        #sendButton:active {
            transform: scale(0.95);
        }
        .typing {
            padding: 10px;
            color: #666;
            font-style: italic;
            display: none;
        }
        .quick-questions {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 10px;
        }
        .quick-btn {
            padding: 8px 15px;
            background: #f0f0f0;
            border: 1px solid #ddd;
            border-radius: 15px;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s;
        }
        .quick-btn:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 AI Chemistry Tutor</h1>
            <p>11th Grade Chemistry - Trial Version</p>
        </div>
        
        <div class="chat-area" id="chatArea">
            <div class="message bot">
                <div class="message-content">
                    Hello! 👋 I'm your chemistry tutor for 11th grade.<br><br>
                    I can help you with:<br>
                    • Atoms and molecules<br>
                    • Elements and compounds<br>
                    • Chemical bonds<br>
                    • States of matter<br>
                    • Chemical reactions<br><br>
                    What would you like to learn about today?
                </div>
            </div>
        </div>
        
        <div class="typing" id="typing">Tutor is typing...</div>
        
        <div class="input-area">
            <div class="quick-questions">
                <button class="quick-btn" onclick="sendQuick('What is an atom?')">What is an atom?</button>
                <button class="quick-btn" onclick="sendQuick('Explain chemical bonding')">Chemical bonding</button>
                <button class="quick-btn" onclick="sendQuick('What are compounds?')">Compounds</button>
            </div>
            <form class="input-form" id="chatForm">
                <input type="text" id="messageInput" placeholder="Ask me anything about chemistry..." autocomplete="off">
                <button type="submit" id="sendButton">Send</button>
            </form>
        </div>
    </div>

    <script>
        const chatArea = document.getElementById('chatArea');
        const chatForm = document.getElementById('chatForm');
        const messageInput = document.getElementById('messageInput');
        const typing = document.getElementById('typing');

        function addMessage(content, isUser) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            contentDiv.textContent = content;
            
            messageDiv.appendChild(contentDiv);
            chatArea.appendChild(messageDiv);
            chatArea.scrollTop = chatArea.scrollHeight;
        }

        function sendQuick(question) {
            messageInput.value = question;
            chatForm.dispatchEvent(new Event('submit'));
        }

        chatForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const message = messageInput.value.trim();
            if (!message) return;
            
            // Add user message
            addMessage(message, true);
            messageInput.value = '';
            
            // Show typing indicator
            typing.style.display = 'block';
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                // Hide typing indicator
                typing.style.display = 'none';
                
                // Add bot response
                addMessage(data.response, false);
            } catch (error) {
                typing.style.display = 'none';
                addMessage('Sorry, I encountered an error. Please try again.', false);
            }
        });

        // Focus input on load
        messageInput.focus();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    
    # Generate response
    response = generate_response(user_message)
    
    # Store in history
    conversation_history.append({
        'user': user_message,
        'bot': response
    })
    
    return jsonify({'response': response})

if __name__ == '__main__':
    print("=" * 60)
    print("AI CHEMISTRY TUTOR - Web Trial")
    print("=" * 60)
    load_chemistry_data()
    print("\n✓ Starting web server...")
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    app.run(debug=True, port=5000, host='0.0.0.0')
