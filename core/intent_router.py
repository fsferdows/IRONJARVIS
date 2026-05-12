"""
JARVIS Intent Router — Command Classification Engine
=====================================================
Classifies user commands into specific intents BEFORE they reach
Mission Control or Agent Mode. This prevents hallucinated task
execution (e.g., building a website when asked to install a package).

Compatible with Python 3.9.
"""

import re
import logging
from typing import Optional

logger = logging.getLogger("JARVIS.IntentRouter")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  INTENT TYPES
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SYSTEM_TASK = "SYSTEM_TASK"       # pip install, system commands, config
PROJECT_TASK = "PROJECT_TASK"     # build website, create app, deploy
SEARCH_TASK = "SEARCH_TASK"       # search google, look up, find info
CHAT_TASK = "CHAT_TASK"           # who are you, how are you, conversation
MEDIA_TASK = "MEDIA_TASK"         # play music, play video
AUTOMATION_TASK = "AUTOMATION_TASK"  # send message, email, schedule
KNOWLEDGE_TASK = "KNOWLEDGE_TASK"   # learn, remember, what do you know about
FILE_TASK = "FILE_TASK"           # read file, create file, list files
AGENT_TASK = "AGENT_TASK"         # activate agent mode, see my screen
FORCE_FAST = "FORCE_FAST"         # instant commands (scroll, volume, back)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PATTERN DEFINITIONS (ordered by priority)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_SYSTEM_PATTERNS = [
    r'\b(?:pip\s+)?install\b',
    r'\bsetup\b.*\b(?:package|module|library|dependency|tool)\b',
    r'\bupdate\b.*\b(?:package|module|pip|system)\b',
    r'\buninstall\b',
    r'\bconfigure\b',
    r'\brestart\b.*\b(?:server|service|system|jarvis)\b',
    r'\bsystem\s+(?:status|info|check|update)\b',
    r'\bcheck\s+(?:cpu|memory|disk|battery|health)\b',
    r'\bopen\s+(?:terminal|finder|settings|preferences)\b',
    r'\brun\s+(?:command|script|python|shell)\b',
    r'\b(?:chmod|chown|mkdir|rm|mv|cp|ls)\b',
    r'\bkill\b.*\b(?:process|app|program)\b',
    r'\b(?:enable|disable|activate|deactivate)\b.*\b(?:feature|mode|module|capability|skill|support|multilingual|language)\b',
    r'\badd\b.*\b(?:capability|feature|support|language)\b',
    r'\b(?:upgrade|improve|enhance)\b.*\b(?:jarvis|yourself|system|capabilities)\b',
    r'\b(?:multilingual|multi-language|translation|translate)\b',
    r'\b(?:understand|speak|talk)\b.*\b(?:language|languages)\b',
    r'\b(?:fix|repair|heal|patch|debug)\b.*\b(?:error|bug|crash|issue|problem|system)\b',
]

_PROJECT_PATTERNS = [
    r'\b(?:create|build|make|generate|design)\b.*\b(?:website|web\s*site|web\s*app|app|application|dashboard|landing\s*page|portfolio|saas|platform)\b',
    r'\b(?:deploy|publish|launch)\b.*\b(?:website|app|project|site|portfolio|to\s+vercel|to\s+netlify|to\s+aws)\b',
    r'\b(?:code|develop|program)\b.*\b(?:website|app|project|feature)\b',
    r'\bscaffold\b',
    r'\bnext\.?js\b|\breact\b|\bvue\b|\bangular\b',
]

_SEARCH_PATTERNS = [
    r'\bsearch\b(?:\s+(?:for|about|on|google))?\b',
    r'\bgoogle\b',
    r'\blook\s*up\b',
    r'\bfind\s+(?:information|info|out|about)\b',
    r'\bwhat\s+is\b.*\b(?:latest|news|price|weather)\b',
    r'\bbrowse\b',
    r'\bnavigate\s+to\b',
    r'\bgo\s+to\b.*\b(?:\.com|\.org|\.io|\.net|https?)\b',
]

_MEDIA_PATTERNS = [
    r'\bplay\b.*\b(?:music|song|video|youtube|audio|podcast)\b',
    r'\bopen\s+(?:spotify|youtube|music|itunes|apple\s*music)\b',
    r'\bstop\s+(?:music|playing|video|audio)\b',
    r'\bpause\b|\bresume\b|\bnext\s+(?:song|track)\b',
    r'\bvolume\b',
]

_AUTOMATION_PATTERNS = [
    r'\bsend\b.*\b(?:message|email|whatsapp|telegram|sms|text)\b',
    r'\bschedule\b|\bremind\b|\bcalendar\b|\bmeeting\b',
    r'\bcreate\s+(?:task|todo|reminder|event|appointment)\b',
    r'\blist\s+(?:tasks|todos|reminders|events)\b',
    r'\bnotif(?:y|ication)\b',
]

_KNOWLEDGE_PATTERNS = [
    r'\b(?:learn|remember|memorize|store)\b',
    r'\bwhat\s+do\s+you\s+know\b',
    r'\bknowledge\b',
    r'\btell\s+me\s+about\b',
    r'\bexplain\b',
    r'\bteach\b',
]

_FILE_PATTERNS = [
    r'\b(?:read|open|view|show|display)\s+(?:file|document)\b',
    r'\b(?:create|write|save|edit)\s+(?:file|document)\b',
    r'\blist\s+(?:files|directory|folder)\b',
    r'\bdelete\s+(?:file|document)\b',
]

_AGENT_PATTERNS = [
    r'\bagent\s+mode\b',
    r'\bsee\s+(?:my\s+)?screen\b',
    r'\bcomputer\s+control\b',
    r'\bautonomous\b',
    r'\bfull\s+control\b',
]

_FORCE_FAST_PATTERNS = [
    r'^scroll\s+(?:down|up|top|bottom)\b',
    r'^go\s+(?:back|forward)\b',
    r'^(?:next|previous)\s+page\b',
    r'^volume\s+(?:up|down|to)\b',
    r'^brightness\s+(?:up|down|to)\b',
    r'^stop\b$',
    r'^pause\b$',
    r'^resume\b$',
    r'^mute\b$',
    r'^unmute\b$',
    r'^refresh\b$',
    r'^reload\b$',
    r'^(?:hi|hello|hey|salam|assalamu)\b$',
    r'^thanks\b$',
    r'^thank\s+you\b$',
    r'^good\s+(?:morning|evening|night|afternoon)\b$',
    r'^how\s+are\s+you\b$',
    r'^who\s+are\s+you\b$',
    r'^what(?:\'s|\s+is)\s+up\b$',
    r'^open\s+(?:google|youtube|spotify|github|gmail)\b$',
    r'^close\s+(?:window|tab|app)\b$',
    r'^(?:what\s+is\s+the\s+)?time\b$',
    r'^(?:what\s+is\s+the\s+)?date\b$',
    r'^(?:how\s+is\s+the\s+)?weather\b$',
    r'^check\s+(?:battery|cpu|memory|system)\b$',
]

_CHAT_PATTERNS = [
    r'^(?:hi|hello|hey|salam|assalamu)\b',
    r'\b(?:wake\s*up|daddy|boss|sir)\b',
    r'\b(?:daddy\'s\s*home|wake\s*up\s*daddy)\b',
    r'\bwho\s+are\s+you\b',
    r'\bhow\s+are\s+you\b',
    r'\bthank(?:s|\s+you)\b',
    r'\bgood\s+(?:morning|evening|night|afternoon)\b',
    r'\bwhat(?:\'s|\s+is)\s+(?:your|up)\b',
    r'\bjoke\b|\bfunny\b|\blaugh\b',
]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  NEGATIVE GATES (prevents misclassification)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Commands that contain "install" but are NOT project tasks
_NOT_PROJECT_KEYWORDS = [
    'install', 'setup', 'configure', 'enable', 'add capability',
    'add support', 'add feature', 'upgrade', 'improve', 'enhance',
    'fix', 'repair', 'heal', 'patch', 'update',
    'learn', 'understand', 'talk', 'speak', 'language',
]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  MAIN CLASSIFIER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def classify_intent(command: str) -> str:
    """
    Classify a user command into a specific intent category.
    
    Uses deterministic regex patterns evaluated in priority order.
    This runs BEFORE any LLM call to prevent hallucinated routing.
    
    Returns one of:
      SYSTEM_TASK, PROJECT_TASK, SEARCH_TASK, CHAT_TASK,
      MEDIA_TASK, AUTOMATION_TASK, KNOWLEDGE_TASK, 
      FILE_TASK, AGENT_TASK
    """
    cmd = command.lower().strip()
    
    # ── Priority 1: Force Fast (v1.1) ──
    # These are commands that MUST execute instantly (e.g. scrolling during voice)
    for pattern in _FORCE_FAST_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"⚡ Intent: FORCE_FAST (matched: {pattern})")
            return FORCE_FAST

    # ── Priority 1.1: Agent Mode (explicit trigger) ──
    
    # ── Priority 1.5: Questions about Status/Time/Progress ──
    # If the user asks "How much time", "What is the status", or ends with a ?, 
    # and it's not a clear "create" or "build" command, it's a CHAT_TASK.
    if any(re.search(p, cmd) for p in [
        r'\b(?:how\s+much\s+time|how\s+long)\b',
        r'\b(?:when|where|what)\s+(?:will|is|are|was)\b.*\b(?:done|ready|finish|complete)\b',
        r'\bstatus\s+of\b',
        r'\bhow\s+is\s+it\s+going\b',
        r'\bprogress\b',
        r'\bwhat\s+are\s+you\s+doing\b'
    ]) or (cmd.endswith('?') and not any(w in cmd for w in ['create', 'build', 'make', 'install', 'setup'])):
        logger.info(f"🎯 Intent: CHAT_TASK (Project Status Question detected)")
        return CHAT_TASK
    
    # ── Priority 2: Chat/greetings (short & conversational) ──
    for pattern in _CHAT_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: CHAT_TASK")
            return CHAT_TASK
    
    # ── Priority 3: System tasks (install, configure, etc.) ──
    # This MUST be checked BEFORE project tasks to prevent
    # "install X so that Y can Z" from being routed to Mission Control
    for pattern in _SYSTEM_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            # Double-check: is this actually a project request disguised?
            has_project_noun = bool(re.search(
                r'\b(?:website|web\s*app|app|dashboard|landing\s*page|portfolio|saas)\b',
                cmd, re.IGNORECASE
            ))
            if not has_project_noun:
                logger.info(f"🎯 Intent: SYSTEM_TASK (matched: {pattern})")
                return SYSTEM_TASK
    
    # ── Priority 4: Media tasks ──
    for pattern in _MEDIA_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: MEDIA_TASK")
            return MEDIA_TASK
    
    # ── Priority 5: Automation tasks ──
    for pattern in _AUTOMATION_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: AUTOMATION_TASK")
            return AUTOMATION_TASK
    
    # ── Priority 6: File tasks ──
    for pattern in _FILE_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: FILE_TASK")
            return FILE_TASK
    
    # ── Priority 7: Knowledge tasks ──
    for pattern in _KNOWLEDGE_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: KNOWLEDGE_TASK")
            return KNOWLEDGE_TASK
    
    # ── Priority 8: Project tasks (must have explicit project nouns) ──
    # NEGATIVE GATE: block if the command is clearly about system improvement
    has_negative = any(kw in cmd for kw in _NOT_PROJECT_KEYWORDS)
    if not has_negative:
        for pattern in _PROJECT_PATTERNS:
            if re.search(pattern, cmd, re.IGNORECASE):
                logger.info(f"🎯 Intent: PROJECT_TASK (matched: {pattern})")
                return PROJECT_TASK
    
    # ── Priority 9: Search tasks ──
    for pattern in _SEARCH_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            logger.info(f"🎯 Intent: SEARCH_TASK")
            return SEARCH_TASK
    
    # ── Default: Chat task (let the LLM handle it conversationally) ──
    logger.info(f"🎯 Intent: CHAT_TASK (default fallback)")
    return CHAT_TASK


def is_project_intent(command: str) -> bool:
    """Quick check: should this command trigger Mission Control / code generation?"""
    return classify_intent(command) == PROJECT_TASK


def is_system_intent(command: str) -> bool:
    """Quick check: is this a system/install/config command?"""
    return classify_intent(command) == SYSTEM_TASK
