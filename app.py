from flask import Flask, render_template_string, request, jsonify
import requests
import os

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>وكيل AI مجاني - Groq</title>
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
        .api-section {
            padding: 15px 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #dee2e6;
        }
        .api-input {
            width: 100%;
            padding: 10px;
            border: 2px solid #667eea;
            border-radius: 8px;
            font-size: 14px;
        }
        .api-hint {
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }
        .chat-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            gap: 10px;
        }
        .message.user { justify-content: flex-start; }
        .message.assistant { justify-content: flex-end; }
        .message-content {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 12px;
            line-height: 1.5;
        }
        .message.user .message-content {
            background: #667eea;
            color: white;
        }
        .message.assistant .message-content {
            background: white;
            color: #333;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .input-area {
            padding: 20px;
            background: white;
            border-radius: 0 0 20px 20px;
            display: flex;
            gap: 10px;
        }
        .input-area input {
            flex: 1;
            padding: 12px;
            border: 2px solid #dee2e6;
            border-radius: 10px;
            font-size: 16px;
        }
        .input-area button {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
        }
        .input-area button:hover { opacity: 0.9; }
        .input-area button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .loading {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #667eea;
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 وكيل AI مجاني</h1>
            <p>مدعوم بـ Groq - أسرع AI في العالم</p>
        </div>
        <div class="api-section">
            <input type="text" id="apiKey" class="api-input" placeholder="أدخل Groq API Key هنا..." value="">
            <div class="api-hint">احصل على API مجاني من: <a href="https://console.groq.com/" target="_blank">console.groq.com</a></div>
        </div>
        <div class="chat-area" id="chatArea">
            <div class="message assistant">
                <div class="message-content">
                    مرحباً! أنا وكيل AI مجاني يعمل بـ Groq.<br>
                    للبدء، أدخل API Key الخاص بك أعلاه (مجاني من console.groq.com)<br>
                    ثم اكتب سؤالك!
                </div>
            </div>
        </div>
        <div class="input-area">
            <input type="text" id="messageInput" placeholder="اكتب رسالتك هنا..." onkeypress="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()" id="sendBtn">إرسال</button>
        </div>
    </div>

    <script>
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const apiKey = document.getElementById('apiKey').value.trim();
            const message = input.value.trim();
            const sendBtn = document.getElementById('sendBtn');
            const chatArea = document.getElementById('chatArea');

            if (!apiKey) {
                alert('الرجاء إدخال Groq API Key أولاً!');
                return;
            }

            if (!message) return;

            // Add user message
            chatArea.innerHTML += `
                <div class="message user">
                    <div class="message-content">${message}</div>
                </div>
            `;
            input.value = '';
            sendBtn.disabled = true;
            sendBtn.textContent = 'جاري الإرسال...';

            // Add loading indicator
            const loadingDiv = document.createElement('div');
            loadingDiv.className = 'message assistant';
            loadingDiv.innerHTML = '<div class="message-content"><span class="loading"></span> <span class="loading"></span> <span class="loading"></span></div>';
            chatArea.appendChild(loadingDiv);
            chatArea.scrollTop = chatArea.scrollHeight;

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message, api_key: apiKey })
                });

                const data = await response.json();
                
                // Remove loading
                loadingDiv.remove();

                if (data.error) {
                    chatArea.innerHTML += `
                        <div class="message assistant">
                            <div class="message-content" style="background: #ff6b6b; color: white;">
                                ❌ خطأ: ${data.error}
                            </div>
                        </div>
                    `;
                } else {
                    chatArea.innerHTML += `
                        <div class="message assistant">
                            <div class="message-content">${data.response}</div>
                        </div>
                    `;
                }
            } catch (error) {
                loadingDiv.remove();
                chatArea.innerHTML += `
                    <div class="message assistant">
                        <div class="message-content" style="background: #ff6b6b; color: white;">
                            ❌ خطأ في الاتصال: ${error.message}
                        </div>
                    </div>
                `;
            }

            sendBtn.disabled = false;
            sendBtn.textContent = 'إرسال';
            chatArea.scrollTop = chatArea.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    api_key = data.get('api_key', '')

    if not api_key:
        return jsonify({'error': 'API Key مفقود'}), 400

    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'llama-3.3-70b-versatile',
                'messages': [{'role': 'user', 'content': message}],
                'temperature': 0.7,
                'max_tokens': 2000
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            return jsonify({'response': ai_response})
        else:
            error_msg = response.json().get('error', {}).get('message', 'خطأ غير معروف')
            return jsonify({'error': f'خطأ من Groq: {error_msg}'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
