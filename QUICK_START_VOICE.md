# ⚡ JARVIS Quick Start - Copy & Paste Commands

## 🎯 Your Mac Personal Assistant with Voice Output Enabled

---

## 🚀 **Step 1: Install Ollama** (One-time only)

```bash
# Install Ollama
brew install ollama

# Download AI model (one time, takes a few minutes)
ollama pull llama3:latest

# Verify it worked
ollama ls
```

You should see:

```
NAME            	ID              	SIZE    	MODIFIED
llama3:latest   	365c0bd3c000    	4.7 GB  	...
```

---

## 🎤 **Step 2: Start Ollama** (Every time before using JARVIS)

**Open Terminal and run:**

```bash
ollama serve
```

Keep this terminal open. You'll see:

```
Ollama is running on http://localhost:11434
```

---

## 🤖 **Step 3: Run JARVIS** (In a NEW terminal)

```bash
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh
```

That's it! JARVIS will:

- ✅ Check if Ollama is running
- ✅ Set up the environment
- ✅ **Test voice output** (you'll hear "JARVIS voice output is working")
- ✅ Start and wait for your commands

---

## 💬 **Using JARVIS**

Once JARVIS starts:

```
→ hello
JARVIS: Hello there! I'm JARVIS, your AI assistant.
[JARVIS SPEAKS THIS BACK TO YOU]

→ what time is it
JARVIS: It is 3:45 PM.
[JARVIS SPEAKS THIS BACK TO YOU]

→ tell me a joke
JARVIS: Why don't scientists trust atoms? Because they make up everything!
[JARVIS SPEAKS THIS BACK TO YOU]

→ open safari
JARVIS: Opening Safari.
[Opens Safari AND speaks response]

→ exit
[JARVIS shuts down]
```

---

## 🔧 **Verify Everything is Working**

### **Test 1: Can your Mac speak?**

```bash
say "Hello, this is JARVIS"
# You should hear a voice
```

### **Test 2: Is Ollama running?**

```bash
curl http://localhost:11434/api/tags
# Should show your models
```

### **Test 3: Start JARVIS with debug info**

```bash
cd "/Users/user/Desktop/Jarvis 2"
source venv_fresh/bin/activate
DEBUG=True python jarvis.py
```

---

## 🎵 **Voice Settings**

Your JARVIS voice is configured as:

```
Voice Type: Daniel (professional male)
Speed: 175 words per minute
Volume: 90%
Output: Always speaks responses
```

### **Change voice (optional):**

View available voices:

```bash
say -v ?
```

### **Test different voices:**

```bash
say -v Victoria "Hello"        # Female voice
say -v Alex "Hello"            # Young male
say -v Daniel "Hello"          # Professional (current)
say -v Samantha "Hello"        # Upbeat
```

---

## 🛑 **Stop JARVIS**

Press in the JARVIS terminal:

```
Ctrl + C
```

Or type:

```
→ exit
```

---

## ⚡ **Fastest Setup** (Copy All & Paste)

```bash
# 1. Install Ollama
brew install ollama

# 2. Download model (takes ~5 mins on first run)
ollama pull llama3:latest

# 3. Start Ollama in Terminal 1
ollama serve

# 4. In Terminal 2, run JARVIS
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh
```

---

## ❓ **FAQ**

**Q: JARVIS doesn't speak**

```bash
# Check if TTS is enabled:
grep SPEECH_OUTPUT_ENABLED /Users/user/Desktop/Jarvis\ 2/.env
# Should show: SPEECH_OUTPUT_ENABLED=True

# Test voice:
say "Test"
```

**Q: "Ollama not responding"**

```bash
# Make sure it's running:
ollama serve
# In another terminal:
ollama ls
```

**Q: Where are the settings?**

```bash
# Edit this file:
/Users/user/Desktop/Jarvis\ 2/.env
```

**Q: How do I customize the voice?**

```bash
# Edit the voice in core/voice.py or:
# Add to .env:
# VOICE_PREFERENCE=Victoria (requires code change)
```

---

## 📊 **What JARVIS Can Do**

- 🎤 Understand your commands
- 🔊 **Speak responses** ✅
- 💻 Open apps on your Mac
- 🌐 Search the web
- 📧 Send emails (configure in .env)
- 📱 Send Telegram messages (configure in .env)
- 🎵 Play music (configure in .env)
- ⏰ Set reminders
- 🧠 Remember your preferences
- And more!

---

## 🚨 **Still Not Working?**

### **Step 1: Check Dependencies**

```bash
source /Users/user/Desktop/Jarvis\ 2/venv_fresh/bin/activate
python -c "import requests, speech_recognition; print('✅ OK')"
```

### **Step 2: Restart Ollama**

```bash
# Kill Ollama (Ctrl+C in its terminal)
# Then:
ollama serve
```

### **Step 3: Full Reinstall (if needed)**

```bash
cd "/Users/user/Desktop/Jarvis 2"
rm -rf venv_fresh
python3 -m venv venv_fresh
source venv_fresh/bin/activate
python -m pip install -r requirements.txt
python jarvis.py
```

---

## 📚 **Documentation**

- Full setup guide: `RUN_JARVIS.md`
- Architecture: `ARCHITECTURE.md`
- Troubleshooting: `TROUBLESHOOTING.md`
- Examples: `EXAMPLES.md`

---

## ✅ **Status**

Your JARVIS is:

- ✅ Configured for text input
- ✅ **Voice output ENABLED** (speaks responses)
- ✅ Ready to use with Ollama
- ✅ Personality enabled (witty mode)
- ✅ Offline fallback ready

**Start here:**

```bash
ollama serve
# New terminal:
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh
```

---

**Last Updated:** February 7, 2026  
**Your Setup:** Ready ✅
