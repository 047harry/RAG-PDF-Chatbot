"""
Voice Input Component — Integrates browser Web Speech API into Streamlit.
No extra Python packages needed — runs entirely in the browser.
"""

import streamlit as st
import streamlit.components.v1 as components


def voice_input_component() -> str | None:
    """
    Render a voice input button that uses the browser's Web Speech API.
    Returns the transcribed text or None if no speech recorded.
    """

    voice_html = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

        .voice-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 12px;
            padding: 16px;
            font-family: 'Inter', sans-serif;
        }

        .mic-btn {
            width: 64px;
            height: 64px;
            border-radius: 50%;
            border: none;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            position: relative;
            overflow: hidden;
        }

        .mic-btn:hover {
            transform: scale(1.08);
            box-shadow: 0 6px 25px rgba(102, 126, 234, 0.55);
        }

        .mic-btn.recording {
            background: linear-gradient(135deg, #f5365c 0%, #f56036 100%);
            box-shadow: 0 4px 20px rgba(245, 54, 92, 0.5);
            animation: pulse-ring 1.5s ease-out infinite;
        }

        @keyframes pulse-ring {
            0% { box-shadow: 0 0 0 0 rgba(245, 54, 92, 0.5); }
            70% { box-shadow: 0 0 0 15px rgba(245, 54, 92, 0); }
            100% { box-shadow: 0 0 0 0 rgba(245, 54, 92, 0); }
        }

        .status-text {
            font-size: 13px;
            color: #8898aa;
            font-weight: 500;
            min-height: 20px;
            text-align: center;
        }

        .status-text.recording {
            color: #f5365c;
            font-weight: 600;
        }

        .status-text.success {
            color: #2dce89;
            font-weight: 600;
        }

        .status-text.error {
            color: #fb6340;
            font-weight: 500;
        }

        .transcript-box {
            width: 100%;
            padding: 12px 16px;
            background: rgba(102, 126, 234, 0.08);
            border: 1px solid rgba(102, 126, 234, 0.2);
            border-radius: 10px;
            font-size: 14px;
            color: #32325d;
            line-height: 1.5;
            min-height: 44px;
            display: none;
            word-wrap: break-word;
        }

        .transcript-box.visible {
            display: block;
        }

        .send-btn {
            padding: 8px 24px;
            border-radius: 8px;
            border: none;
            background: linear-gradient(135deg, #2dce89 0%, #2dceab 100%);
            color: white;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: none;
            box-shadow: 0 3px 10px rgba(45, 206, 137, 0.3);
        }

        .send-btn.visible {
            display: inline-block;
        }

        .send-btn:hover {
            transform: translateY(-1px);
            box-shadow: 0 5px 15px rgba(45, 206, 137, 0.4);
        }

        /* Dark mode support */
        @media (prefers-color-scheme: dark) {
            .transcript-box {
                background: rgba(102, 126, 234, 0.12);
                border-color: rgba(102, 126, 234, 0.25);
                color: #e0e0e0;
            }
            .status-text {
                color: #a0aec0;
            }
        }
    </style>

    <div class="voice-container">
        <button class="mic-btn" id="micBtn" onclick="toggleRecording()">🎤</button>
        <div class="status-text" id="statusText">Click the mic to speak</div>
        <div class="transcript-box" id="transcriptBox"></div>
        <button class="send-btn" id="sendBtn" onclick="sendTranscript()">📤 Send to Chat</button>
    </div>

    <script>
        let recognition = null;
        let isRecording = false;
        let finalTranscript = '';

        // Check browser support
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (!SpeechRecognition) {
            document.getElementById('statusText').textContent = '⚠️ Speech recognition not supported. Use Chrome or Edge.';
            document.getElementById('statusText').className = 'status-text error';
            document.getElementById('micBtn').disabled = true;
            document.getElementById('micBtn').style.opacity = '0.5';
        } else {
            recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = true;
            recognition.lang = 'en-US';

            recognition.onresult = function(event) {
                let interimTranscript = '';
                finalTranscript = '';

                for (let i = 0; i < event.results.length; i++) {
                    if (event.results[i].isFinal) {
                        finalTranscript += event.results[i][0].transcript;
                    } else {
                        interimTranscript += event.results[i][0].transcript;
                    }
                }

                const box = document.getElementById('transcriptBox');
                box.textContent = finalTranscript || interimTranscript;
                box.className = 'transcript-box visible';
            };

            recognition.onend = function() {
                stopRecordingUI();
                if (finalTranscript.trim()) {
                    document.getElementById('statusText').textContent = '✅ Speech captured! Click Send or speak again.';
                    document.getElementById('statusText').className = 'status-text success';
                    document.getElementById('sendBtn').className = 'send-btn visible';
                }
            };

            recognition.onerror = function(event) {
                stopRecordingUI();
                let msg = '⚠️ Error: ';
                switch(event.error) {
                    case 'no-speech': msg += 'No speech detected. Try again.'; break;
                    case 'audio-capture': msg += 'No microphone found.'; break;
                    case 'not-allowed': msg += 'Microphone access denied. Allow it in browser settings.'; break;
                    default: msg += event.error;
                }
                document.getElementById('statusText').textContent = msg;
                document.getElementById('statusText').className = 'status-text error';
            };
        }

        function toggleRecording() {
            if (isRecording) {
                recognition.stop();
                stopRecordingUI();
            } else {
                finalTranscript = '';
                document.getElementById('transcriptBox').textContent = '';
                document.getElementById('sendBtn').className = 'send-btn';
                recognition.start();
                isRecording = true;
                document.getElementById('micBtn').className = 'mic-btn recording';
                document.getElementById('statusText').textContent = '🔴 Listening... Click mic to stop';
                document.getElementById('statusText').className = 'status-text recording';
            }
        }

        function stopRecordingUI() {
            isRecording = false;
            document.getElementById('micBtn').className = 'mic-btn';
        }

        function sendTranscript() {
            if (finalTranscript.trim()) {
                // Send transcript to Streamlit via query params hack
                const encodedText = encodeURIComponent(finalTranscript.trim());
                window.parent.postMessage({
                    type: 'streamlit:setComponentValue',
                    value: finalTranscript.trim()
                }, '*');

                // Also store in sessionStorage for Streamlit to pick up
                try {
                    window.parent.document.querySelector('[data-testid="stChatInputTextArea"]').value = finalTranscript.trim();
                    // Trigger input event
                    const inputEvent = new Event('input', { bubbles: true });
                    window.parent.document.querySelector('[data-testid="stChatInputTextArea"]').dispatchEvent(inputEvent);
                } catch(e) {
                    // Fallback: use Streamlit component communication
                    console.log('Using component value communication');
                }

                document.getElementById('statusText').textContent = '📤 Sent! You can speak again.';
                document.getElementById('statusText').className = 'status-text success';
                document.getElementById('sendBtn').className = 'send-btn';
            }
        }
    </script>
    """

    # Render the voice component and capture returned value
    result = components.html(voice_html, height=220, scrolling=False)

    return result
