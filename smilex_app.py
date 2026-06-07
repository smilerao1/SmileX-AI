import subprocess
import webbrowser
import pyautogui
import os
import sys
import re
import threading
import time
import json
import webview
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# ── Config Path ────────────────────────────────────────
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, 'smilex_config.json')
ASSISTANT_NAME = "SmileX"

app = Flask(__name__, static_folder=BASE_DIR)
CORS(app)
pyautogui.FAILSAFE = False

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
if not os.path.exists(CHROME):
    CHROME = r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'

# ── API Key Management ─────────────────────────────────
def load_api_key():
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                data = json.load(f)
                return data.get('api_key', '')
    except:
        pass
    return ''

def save_api_key(key):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump({'api_key': key}, f)
        return True
    except:
        return False

def get_groq_client():
    key = load_api_key()
    if not key:
        return None
    try:
        from groq import Groq
        return Groq(api_key=key)
    except:
        return None

conversation_history = []

# ── PC Commands ────────────────────────────────────────
def handle_pc_command(command):
    cmd = command.lower().strip()

    sites = {
        'youtube': 'https://youtube.com',
        'facebook': 'https://facebook.com',
        'instagram': 'https://instagram.com',
        'whatsapp': 'https://web.whatsapp.com',
        'twitter': 'https://twitter.com',
        'tiktok': 'https://tiktok.com',
        'netflix': 'https://netflix.com',
        'gmail': 'https://mail.google.com',
        'google': 'https://google.com',
        'reddit': 'https://reddit.com',
        'github': 'https://github.com',
        'amazon': 'https://amazon.com',
        'wikipedia': 'https://wikipedia.org',
        'linkedin': 'https://linkedin.com',
        'spotify': 'https://open.spotify.com',
        'twitch': 'https://twitch.tv',
        'discord': 'https://discord.com/app',
        'chatgpt': 'https://chat.openai.com',
        'claude': 'https://claude.ai',
    }
    for site, url in sites.items():
        if f'open {site}' in cmd or f'go to {site}' in cmd:
            open_url(url)
            return f"Opening {site.title()}!"

    if re.search(r'\bsearch\b', cmd):
        query = re.sub(r'(search for|search|google|on google|on youtube)', '', cmd).strip()
        if 'youtube' in cmd:
            open_url(f'https://youtube.com/results?search_query={query}')
            return f"Searching YouTube for {query}!"
        open_url(f'https://google.com/search?q={query}')
        return f"Searching Google for {query}!"

    if 'open chrome' in cmd or 'open browser' in cmd:
        try: subprocess.Popen(CHROME)
        except: webbrowser.open('https://google.com')
        return "Opening Chrome!"

    system_apps = {
        'notepad': 'notepad.exe', 'calculator': 'calc.exe',
        'paint': 'mspaint.exe', 'task manager': 'taskmgr.exe',
        'file explorer': 'explorer.exe', 'explorer': 'explorer.exe',
        'control panel': 'control.exe', 'cmd': 'cmd.exe',
        'command prompt': 'cmd.exe', 'powershell': 'powershell.exe',
        'word': 'winword.exe', 'excel': 'excel.exe',
        'powerpoint': 'powerpnt.exe', 'sticky notes': 'stikynot.exe',
        'snipping tool': 'snippingtool.exe', 'vlc': 'vlc.exe',
        'spotify': 'spotify.exe', 'discord': 'discord.exe',
        'steam': 'steam.exe', 'vs code': 'code.exe',
        'visual studio code': 'code.exe', 'edge': 'msedge.exe',
        'firefox': 'firefox.exe', 'zoom': 'zoom.exe',
        'skype': 'skype.exe', 'telegram': 'telegram.exe',
        'settings': 'ms-settings:', 'store': 'ms-windows-store:',
        'camera': 'microsoft.windows.camera:', 'photos': 'ms-photos:',
        'maps': 'bingmaps:', 'clock': 'ms-clock:',
    }
    for app_key, app_exe in system_apps.items():
        if f'open {app_key}' in cmd or f'launch {app_key}' in cmd or f'start {app_key}' in cmd:
            try:
                if ':' in app_exe: os.system(f'start {app_exe}')
                else: subprocess.Popen(app_exe)
                return f"Opening {app_key.title()}!"
            except:
                return f"Could not open {app_key.title()}."

    open_match = re.search(r'(?:open|launch|start|run)\s+(.+)', cmd)
    if open_match:
        app_name = open_match.group(1).strip()
        try:
            subprocess.Popen(app_name + '.exe')
            return f"Opening {app_name.title()}!"
        except:
            try:
                os.system(f'start "" "{app_name}"')
                return f"Opening {app_name.title()}!"
            except:
                return f"Couldn't find {app_name}."

    close_match = re.search(r'close\s+(.+)', cmd)
    if close_match:
        app_name = close_match.group(1).strip()
        os.system(f'taskkill /f /im {app_name}.exe 2>nul')
        return f"Closed {app_name.title()}!"

    if 'close window' in cmd: pyautogui.hotkey('alt','f4'); return "Window closed!"
    if 'minimize' in cmd and ('all' in cmd or 'everything' in cmd): pyautogui.hotkey('win','d'); return "All windows minimized!"
    if 'minimize' in cmd: pyautogui.hotkey('win','down'); return "Window minimized!"
    if 'maximize' in cmd: pyautogui.hotkey('win','up'); return "Window maximized!"
    if 'screenshot' in cmd:
        path = os.path.join(os.path.expanduser('~'), 'Desktop', f'screenshot_{int(time.time())}.png')
        pyautogui.screenshot(path); return "Screenshot saved to Desktop!"

    vol_match = re.search(r'volume\s+(\d+)', cmd)
    if vol_match:
        level = int(vol_match.group(1))
        for _ in range(50): pyautogui.press('volumedown')
        for _ in range(level//2): pyautogui.press('volumeup')
        return f"Volume set to {level}%!"
    if 'volume up' in cmd or 'louder' in cmd:
        for _ in range(5): pyautogui.press('volumeup'); return "Volume increased!"
    if 'volume down' in cmd or 'quieter' in cmd:
        for _ in range(5): pyautogui.press('volumedown'); return "Volume decreased!"
    if 'mute' in cmd: pyautogui.press('volumemute'); return "Muted!"
    if 'unmute' in cmd: pyautogui.press('volumemute'); return "Unmuted!"
    if 'play' in cmd and 'music' in cmd: pyautogui.press('playpause'); return "Playing!"
    if 'pause' in cmd: pyautogui.press('playpause'); return "Paused!"
    if 'next song' in cmd or 'skip' in cmd: pyautogui.press('nexttrack'); return "Next track!"
    if 'previous song' in cmd: pyautogui.press('prevtrack'); return "Previous track!"

    type_match = re.search(r'(?:type|write|input)\s+(.+)', cmd)
    if type_match:
        pyautogui.typewrite(type_match.group(1).strip(), interval=0.05)
        return f"Typed!"

    if 'copy' in cmd and 'paste' not in cmd: pyautogui.hotkey('ctrl','c'); return "Copied!"
    if 'paste' in cmd: pyautogui.hotkey('ctrl','v'); return "Pasted!"
    if 'undo' in cmd: pyautogui.hotkey('ctrl','z'); return "Undone!"
    if 'redo' in cmd: pyautogui.hotkey('ctrl','y'); return "Redone!"
    if 'select all' in cmd: pyautogui.hotkey('ctrl','a'); return "Selected all!"
    if 'save file' in cmd: pyautogui.hotkey('ctrl','s'); return "Saved!"
    if 'new tab' in cmd: pyautogui.hotkey('ctrl','t'); return "New tab!"
    if 'close tab' in cmd: pyautogui.hotkey('ctrl','w'); return "Tab closed!"
    if 'refresh' in cmd: pyautogui.press('f5'); return "Refreshed!"
    if 'switch window' in cmd or 'alt tab' in cmd: pyautogui.hotkey('alt','tab'); return "Switching!"
    if 'show desktop' in cmd: pyautogui.hotkey('win','d'); return "Desktop!"
    if 'scroll up' in cmd: pyautogui.scroll(5); return "Scrolled up!"
    if 'scroll down' in cmd: pyautogui.scroll(-5); return "Scrolled down!"

    if 'open downloads' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Downloads')]); return "Downloads folder!"
    if 'open documents' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Documents')]); return "Documents folder!"
    if 'open pictures' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Pictures')]); return "Pictures folder!"
    if 'open desktop' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Desktop')]); return "Desktop folder!"
    if 'open music' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Music')]); return "Music folder!"
    if 'open videos' in cmd: subprocess.Popen(['explorer.exe', os.path.join(os.path.expanduser('~'),'Videos')]); return "Videos folder!"

    if 'lock' in cmd and ('pc' in cmd or 'screen' in cmd): os.system('rundll32.exe user32.dll,LockWorkStation'); return "PC locked!"
    if 'sleep' in cmd and 'pc' in cmd: os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0'); return "Sleeping!"
    if 'shutdown' in cmd and ('pc' in cmd or 'computer' in cmd): os.system('shutdown /s /t 5'); return "Shutting down in 5 seconds!"
    if 'restart' in cmd and ('pc' in cmd or 'computer' in cmd): os.system('shutdown /r /t 5'); return "Restarting in 5 seconds!"
    if 'cancel shutdown' in cmd: os.system('shutdown /a'); return "Shutdown cancelled!"
    if 'dark mode' in cmd: os.system('reg add HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize /v AppsUseLightTheme /t REG_DWORD /d 0 /f'); return "Dark mode on!"
    if 'light mode' in cmd: os.system('reg add HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize /v AppsUseLightTheme /t REG_DWORD /d 1 /f'); return "Light mode on!"
    if 'wifi off' in cmd: os.system('netsh interface set interface "Wi-Fi" disabled'); return "WiFi disabled!"
    if 'wifi on' in cmd: os.system('netsh interface set interface "Wi-Fi" enabled'); return "WiFi enabled!"

    return None

def open_url(url):
    try: subprocess.Popen([CHROME, url])
    except: webbrowser.open(url)

# ── Groq AI ────────────────────────────────────────────
def ask_smilex(user_input):
    client = get_groq_client()
    if not client:
        return "Please set your Groq API key first in Settings!"
    conversation_history.append({"role": "user", "content": user_input})
    messages = [{"role": "system", "content": f"You are {ASSISTANT_NAME}, a smart AI like Iron Man JARVIS. Keep responses short, max 2 sentences."}] + conversation_history
    try:
        response = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=messages, max_tokens=300)
        reply = response.choices[0].message.content
        conversation_history.append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        return f"AI Error: {str(e)}"

# ── Flask Routes ───────────────────────────────────────
@app.route('/')
def index():
    # Show setup page if no API key
    if not load_api_key():
        return send_from_directory(BASE_DIR, 'smilex_setup.html')
    return send_from_directory(BASE_DIR, 'smilex_ui.html')

@app.route('/check_key')
def check_key():
    key = load_api_key()
    return jsonify({"has_key": bool(key)})

@app.route('/save_key', methods=['POST'])
def save_key():
    data = request.json
    key = data.get('api_key', '').strip()
    if not key.startswith('gsk_'):
        return jsonify({"success": False, "error": "Invalid key! Must start with gsk_"})
    if save_api_key(key):
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Could not save key"})

@app.route('/command', methods=['POST'])
def command():
    data = request.json
    result = handle_pc_command(data.get('text', ''))
    if result:
        return jsonify({"success": True, "response": result, "type": "pc"})
    return jsonify({"success": False, "response": None, "type": "ai"})

@app.route('/ask', methods=['POST'])
def ask():
    reply = ask_smilex(request.json.get('text', ''))
    return jsonify({"response": reply})

def run_flask():
    app.run(port=5001, debug=False, use_reloader=False)

if __name__ == '__main__':
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()
    time.sleep(1)
    webview.create_window('SmileX AI', 'http://localhost:5001', width=1280, height=760, resizable=True)
    webview.start()
