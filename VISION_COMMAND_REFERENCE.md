# 🎥 JARVIS Vision Memory - Command Reference Card

## Quick Commands

### Activate Vision

```
"Go vision"
"Activate vision mode"
"Screen vision on"
"Start watching"
```

### Screen Tasks (While Vision Active)

```
"Click [element name]"
"Type [text]"
"Scroll [direction]"
"Find [element]"
"Navigate to [page]"
```

### Check Status

```
"Vision status"
"What do you see?"
"Describe the screen"
"Current screen"
"Vision info"
```

### Deactivate Vision

```
"Go blind"
"Blind mode"
"Stop watching"
"Disable vision"
"Vision off"
```

---

## Features at a Glance

| Feature           | Status        | Description                        |
| ----------------- | ------------- | ---------------------------------- |
| Screen Capture    | ✅ Active     | Every 2 seconds                    |
| Visual Memory     | ✅ Persistent | Remembers everything               |
| Change Detection  | ✅ Automatic  | Detects UI changes                 |
| Task Execution    | ✅ Available  | Click, type, navigate              |
| Context Awareness | ✅ Integrated | Visual context in AI               |
| Multiple Modes    | ✅ Supported  | BLIND, PASSIVE, ACTIVE, CONTINUOUS |

---

## Vision Modes

- **BLIND** (🚫): No monitoring
- **PASSIVE** (👁️): Watch only, no tasks
- **ACTIVE** (👁️✋): Watch & execute tasks
- **CONTINUOUS** (👁️✋⚙️): Full automation (default)

---

## What JARVIS Remembers

- ✅ Screen content & layout
- ✅ All visible text (OCR)
- ✅ UI element locations
- ✅ Changes between frames
- ✅ Temporal sequence
- ✅ Tagged by importance

---

## How Long Data Stored

- 🕐 Live: Current session
- 📅 Memory: Up to 7 days
- 🔄 Cleanup: Automatic after 7 days
- 🗑️ Manual: Restart JARVIS to clear

---

## Performance

| Metric                  | Value                      |
| ----------------------- | -------------------------- |
| Capture Interval        | 2 seconds (adjustable)     |
| Memory Entries          | Up to 1000 (adjustable)    |
| CPU Usage               | ~5-10%                     |
| Memory per 100 Captures | 5-10 MB                    |
| Full Screen Size        | ~50-100 MB (1000 captures) |

---

## Integration Points

- 🧠 JARVIS Brain integration
- 📝 LLM prompt context
- 🎯 Task execution
- 📊 Memory management
- 🔧 Configuration

---

## File Locations

Core Implementation:

- `core/vision_memory_system.py` - Main system
- `core/vision_integration.py` - Brain integration

Documentation:

- `VISION_MEMORY_COMPLETE.md` - Full guide
- `VISION_MEMORY_INTEGRATION.md` - Technical details
- `VISION_MEMORY_QUICK_START.md` - User guide

---

## Troubleshooting

| Issue               | Solution                        |
| ------------------- | ------------------------------- |
| Won't activate      | Check JARVIS running, restart   |
| Can't find element  | Try specific description        |
| Memory large        | Auto-clears after 7 days        |
| Tasks not executing | Check mode is ACTIVE/CONTINUOUS |

---

## Privacy Summary

- 🔒 Local storage only
- 🔐 No cloud transmission
- ⏰ Auto-deleted after 7 days
- 🗑️ Manual clear available
- 👤 User controlled

---

## Next Steps

1. Start JARVIS
2. Say "Go vision"
3. Test: "What do you see?"
4. Execute: "Click [something]"
5. End: "Go blind"

---

## Documentation

- **Quick Start**: `VISION_MEMORY_QUICK_START.md`
- **Full Guide**: `VISION_MEMORY_INTEGRATION.md`
- **Complete Info**: `VISION_MEMORY_COMPLETE.md`

---

**Status: ✅ Production Ready**

JARVIS can now see and remember your screen!
