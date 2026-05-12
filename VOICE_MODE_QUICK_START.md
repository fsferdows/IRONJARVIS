# 🎤 VOICE MODE - Quick Start & Test Guide

## ✅ Current Configuration Status

Your JARVIS is now set to:

```
✅ TEXT_ONLY_MODE=False            (MICROPHONE ENABLED)
✅ SPEECH_OUTPUT_ENABLED=True      (VOICE OUTPUT ENABLED)
✅ TTS_ENGINE=system               (macOS say command)
✅ AUTO_SPEAK=True                 (Auto voice responses)
✅ WAKE_WORD=jarvis                (Listen for: "jarvis", "hey jarvis", etc.)
✅ VOICE_RATE=175 WPM              (Professional speaking speed)
✅ CONTINUOUS_MODE=True            (Always ready)
```

---

## 🚀 Quick Start (3 Steps)

### **Step 1: Open Terminal 1 - Start Ollama**

```bash
ollama serve
```

Wait for: `Listening on 127.0.0.1:11434`

### **Step 2: Open Terminal 2 - Start JARVIS**

```bash
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh
```

Wait for:

```
✓ Voice Interface initialized
JARVIS: Hello Boss! I'm ready to help you.
🎤 Listening for 'jarvis'...
```

### **Step 3: Speak Your Command**

Say clearly: `"Hey jarvis, open safari"`

JARVIS will:

1. 🎤 Recognize what you said
2. 🧠 Process your command
3. 🔊 Respond with voice
4. ⚡ Execute the action (open Safari)

---

## 🎯 Simple Test Commands

Try these in order:

### **Test 1: Greeting (5 seconds)**

```
You: "Hey jarvis"
Expected: JARVIS greets you back
```

### **Test 2: Time Check (10 seconds)**

```
You: "What time is it"
Expected: JARVIS tells you the current time
```

### **Test 3: Open an App (15 seconds)**

```
You: "Open safari"
Expected: Safari opens + JARVIS confirms
```

### **Test 4: Web Search (20 seconds)**

```
You: "Search for weather in karachi"
Expected: Browser opens with search results
```

### **Test 5: YouTube Video (25 seconds)**

```
You: "Play the weeknd on youtube"
Expected: YouTube opens and plays video
```

### **Test 6: Joke (10 seconds)**

```
You: "Tell me a joke"
Expected: JARVIS tells you a joke and speaks it
```

---

## 🔊 Voice Output Test

If JARVIS doesn't speak after responding, test the voice system:

```bash
# Test if your Mac can speak
say "Hello, this is a test"

# If you hear this, voice output works!
```

If you don't hear anything:

1. Check Mac Volume (not muted)
2. Check Sound Settings → Output

---

## 🎤 Voice Input Test

If JARVIS doesn't hear you:

```bash
# Test microphone
python -c "import speech_recognition as sr; print('Mics:', sr.Microphone().list_microphone_indexes())"
```

If no microphone appears:

1. Check System Preferences > Sound > Input
2. Select your microphone
3. Try again

---

## 📝 What to Expect

### **First Run:**

```
╔═════════════════════════════════════╗
║ JARVIS - Your AI Assistant         ║
╚═════════════════════════════════════╝

✓ Initializing voice interface...
✓ Connecting to Ollama (localhost:11434)
✓ Loading AI brain...
✓ Setting up microphone...

JARVIS: Hello Boss! Ready to assist.

🎤 Listening for 'jarvis'...

[WAITING FOR YOUR VOICE COMMAND]
```

### **After You Speak:**

```
🎤 You said: "open youtube"

JARVIS: Opening YouTube for you.
[JARVIS SPEAKS THIS OUT LOUD]

[YouTube opens in your browser]

✓ Task completed
🎤 Listening for 'jarvis'...
```

---

## 🎵 Advanced Commands to Try

Once basic commands work:

```
"open spotify and play some music"
"search youtube for python tutorial"
"what is machine learning"
"tell me about artificial intelligence"
"increase mac volume"
"what's the date today"
"send email to my boss"
"open my documents"
```

---

## ⚠️ Troubleshooting

### **Problem: JARVIS doesn't respond**

```bash
# Make sure Ollama is running in Terminal 1
ollama serve

# Try a simple local test
curl http://localhost:11434/api/tags
# Should show: "llama3:latest"
```

### **Problem: JARVIS listens but doesn't speak**

```bash
# Test voice output
say "Testing voice"

# If it works, restart JARVIS in Terminal 2
Ctrl+C  (stop JARVIS)
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh  (restart)
```

### **Problem: Microphone not detected**

```bash
# Check System Preferences
# System Preferences → Sound → Input → Select microphone

# Or set microphone in .env:
# MICROPHONE_INDEX=0  (try 0, 1, 2, etc.)
```

### **Problem: Crashes with audio error (||PaMacCore||)**

```bash
# If you see CoreAudio errors, this is normal on macOS
# They don't affect functionality

# If JARVIS stops working:
# 1. Stop JARVIS (Ctrl+C)
# 2. Check that Ollama is still running
# 3. Restart JARVIS
```

---

## ✅ Verification Checklist

- [ ] Ollama is running (`ollama serve`)
- [ ] JARVIS starts without errors
- [ ] You see "Listening for 'jarvis'..."
- [ ] JARVIS responds to voice commands
- [ ] JARVIS speaks responses aloud
- [ ] Opening apps works (safari, chrome, finder)
- [ ] Web searches work (opens browser with results)
- [ ] YouTube videos play
- [ ] Questions are answered
- [ ] Jokes are told

If all checked ✅: **You're ready to use JARVIS!**

---

## 🎤 Voice Mode Features

### What JARVIS Hears:

- "jarvis"
- "hey jarvis"
- "hey fs"
- "computer"
- [followed by your command]

### What JARVIS Does:

- ✅ Opens applications
- ✅ Searches the web
- ✅ Plays videos on YouTube
- ✅ Plays music on Spotify
- ✅ Answers questions
- ✅ Tells jokes
- ✅ Sends emails (with setup)
- ✅ Controls your Mac
- ✅ Manages files
- ✅ And much more!

### How JARVIS Responds:

- 🔊 Speaks back to you
- 💬 Natural conversation
- ⚡ Executes tasks
- 🧠 Learns your preferences

---

## 🚀 You're Ready!

Just run:

```bash
# Terminal 1:
ollama serve

# Terminal 2:
bash /Users/user/Desktop/Jarvis\ 2/run_jarvis.sh

# Then speak:
"Hey jarvis, open youtube"
```

**Enjoy your AI assistant! 🎉**

---

**Status:** ✅ VOICE MODE READY  
**Microphone:** ✅ ENABLED  
**Voice Output:** ✅ ENABLED  
**All Features:** ✅ ACTIVE

Start talking to JARVIS now!
