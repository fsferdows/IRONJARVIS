#!/usr/bin/env python3
"""
JARVIS Autonomous Task Execution - Complete Examples
═════════════════════════════════════════════════════════════════════════════

Demonstrates all autonomous task types and demon mode capabilities.
Copy and paste examples to test functionality.
"""

# ═════════════════════════════════════════════════════════════════════════════
# DEMON MODE ACTIVATION
# ═════════════════════════════════════════════════════════════════════════════

DEMON_MODE_EXAMPLES = """
📍 ACTIVATE DEMON MODE (Full Autonomy)
────────────────────────────────────────────────────────────────────────

User: Enable demon mode
Expected: JARVIS enables full autonomous operation
Result: All future commands execute without permission checks

User: Turn on demon mode
Expected: Same as above
Result: Demon mode active

User: Go demon
Expected: Casual way to activate demon mode
Result: Full autonomy enabled

────────────────────────────────────────────────────────────────────────

📍 DISABLE DEMON MODE (Back to Normal)
────────────────────────────────────────────────────────────────────────

User: Disable demon mode
Expected: Return to normal operation
Result: All commands require permission again

User: Deactivate demon mode
Expected: Same as above
Result: Demon mode disabled, back to QUERY mode

User: Stop demon
Expected: Another way to disable
Result: Normal operation resumed
"""

# ═════════════════════════════════════════════════════════════════════════════
# JAVASCRIPT EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

JAVASCRIPT_EXAMPLES = """
📍 SIMPLE JAVASCRIPT EXECUTION
────────────────────────────────────────────────────────────────────────

1️⃣ Basic Math
   User: Run JavaScript: return 2 + 2
   Expected: ✅ SUCCESS
   Result: 4

   User: Execute: Math.sqrt(16)
   Expected: ✅ SUCCESS
   Result: 4

   User: Eval: Math.random()
   Expected: ✅ SUCCESS
   Result: 0.xyz (random number)

────────────────────────────────────────────────────────────────────────

2️⃣ String Operations
   User: Run JavaScript: return "hello".toUpperCase()
   Expected: ✅ SUCCESS
   Result: HELLO

   User: Execute: "JARVIS".length
   Expected: ✅ SUCCESS
   Result: 6

   User: Eval: "Welcome " + "to JARVIS"
   Expected: ✅ SUCCESS
   Result: Welcome to JARVIS

────────────────────────────────────────────────────────────────────────

3️⃣ Browser DOM Manipulation
   User: Run JavaScript: return document.title
   Expected: ✅ SUCCESS
   Result: [Current page title]

   User: Execute: document.body.innerHTML.length
   Expected: ✅ SUCCESS
   Result: [Number of characters on page]

   User: Eval: document.querySelectorAll('button').length
   Expected: ✅ SUCCESS
   Result: [Number of buttons on page]

────────────────────────────────────────────────────────────────────────

4️⃣ Form Manipulation
   User: Run JavaScript: document.getElementById('email').value = 'test@example.com'; return 'done'
   Expected: ✅ SUCCESS
   Result: done
   Side effect: Email field filled

   User: Execute: document.querySelector('button').click(); return 'clicked'
   Expected: ✅ SUCCESS
   Result: clicked
   Side effect: Button clicked

────────────────────────────────────────────────────────────────────────

5️⃣ Array & Object Operations
   User: Run JavaScript: return [1, 2, 3, 4, 5].map(x => x * 2)
   Expected: ✅ SUCCESS
   Result: [2, 4, 6, 8, 10]

   User: Execute: const obj = {name: 'JARVIS', version: 2}; return obj.name
   Expected: ✅ SUCCESS
   Result: JARVIS

────────────────────────────────────────────────────────────────────────

6️⃣ Async Operations (with proper handling)
   User: Run JavaScript: return fetch('https://api.example.com/data').then(r => r.json())
   Expected: ✅ SUCCESS (with fallback if network fails)
   Result: [API response data]

   User: Execute: setTimeout(() => 'delayed', 1000)
   Expected: ✅ SUCCESS
   Result: [Promise object or delayed result]
"""

# ═════════════════════════════════════════════════════════════════════════════
# APPLESCRIPT EXAMPLES (macOS)
# ═════════════════════════════════════════════════════════════════════════════

APPLESCRIPT_EXAMPLES = """
📍 APPLESCRIPT AUTOMATION (macOS Only)
────────────────────────────────────────────────────────────────────────

1️⃣ Application Control
   User: Run AppleScript: tell app "Finder" to activate
   Expected: ✅ SUCCESS
   Side effect: Finder window comes to foreground

   User: Execute AppleScript: open location "https://google.com"
   Expected: ✅ SUCCESS
   Side effect: Browser opens Google

   User: AppleScript: quit app "Safari"
   Expected: ✅ SUCCESS
   Side effect: Safari closes

────────────────────────────────────────────────────────────────────────

2️⃣ Clipboard Operations
   User: Run AppleScript: set the clipboard to "Hello JARVIS"
   Expected: ✅ SUCCESS
   Side effect: Clipboard contains "Hello JARVIS"

   User: Execute: the clipboard
   Expected: ✅ SUCCESS
   Result: [Current clipboard content]

────────────────────────────────────────────────────────────────────────

3️⃣ File Operations
   User: Run AppleScript: tell app "Finder" to make new folder at desktop with properties {name:"TestFolder"}
   Expected: ✅ SUCCESS
   Side effect: New folder created on desktop

   User: Execute: POSIX path of (path to desktop)
   Expected: ✅ SUCCESS
   Result: /Users/[username]/Desktop

────────────────────────────────────────────────────────────────────────

4️⃣ System Notifications
   User: Run AppleScript: display notification "JARVIS is ready!" with title "System Alert"
   Expected: ✅ SUCCESS
   Side effect: Notification appears

   User: Execute: display dialog "What's your name?" default answer ""
   Expected: ✅ SUCCESS
   Result: User input returned

────────────────────────────────────────────────────────────────────────

5️⃣ App Communication
   User: Run AppleScript: tell app "Mail" to activate
   Expected: ✅ SUCCESS
   Side effect: Mail app opens

   User: Execute: tell app "System Events" to keystroke "a" using command down
   Expected: ✅ SUCCESS
   Side effect: Select all (Cmd+A)

────────────────────────────────────────────────────────────────────────

6️⃣ Text Input
   User: Run AppleScript: tell app "System Events" to type "Hello JARVIS"
   Expected: ✅ SUCCESS
   Side effect: Text typed in active field

   User: Execute: tell app "System Events" to key code 51 using shift down
   Expected: ✅ SUCCESS
   Side effect: Shift+Delete pressed (varies by keyboard)
"""

# ═════════════════════════════════════════════════════════════════════════════
# SCREEN INTERACTION EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

SCREEN_INTERACTION_EXAMPLES = """
📍 SCREEN INTERACTION (Requires Vision Mode Active)
────────────────────────────────────────────────────────────────────────

Prerequisites: "Go vision" (activate screen vision)

────────────────────────────────────────────────────────────────────────

1️⃣ CLICKING ELEMENTS
   User: Click the login button
   Expected: ✅ SUCCESS
   Side effect: Login button clicked

   User: Click the submit button
   Expected: ✅ SUCCESS
   Side effect: Form submitted

   User: Click the search field
   Expected: ✅ SUCCESS
   Side effect: Search field focused

   User: Tap the profile icon
   Expected: ✅ SUCCESS
   Side effect: Profile menu opens

   User: Press the X button
   Expected: ✅ SUCCESS
   Side effect: Dialog/window closed

────────────────────────────────────────────────────────────────────────

2️⃣ TYPING TEXT
   User: Type the email
   Expected: JARVIS prompts for email (if in QUERY mode) or types
   Side effect: Email typed in focused field

   User: Type: hello@example.com
   Expected: ✅ SUCCESS
   Side effect: Email address typed

   User: Enter: myPassword123
   Expected: ✅ SUCCESS
   Side effect: Password typed in focused field

   User: Write: "This is a test message"
   Expected: ✅ SUCCESS
   Side effect: Message typed in text field

────────────────────────────────────────────────────────────────────────

3️⃣ SCROLLING
   User: Scroll down
   Expected: ✅ SUCCESS
   Side effect: Page scrolls down

   User: Scroll up
   Expected: ✅ SUCCESS
   Side effect: Page scrolls up

   User: Scroll left
   Expected: ✅ SUCCESS
   Side effect: Horizontal scroll left

   User: Scroll right
   Expected: ✅ SUCCESS
   Side effect: Horizontal scroll right

────────────────────────────────────────────────────────────────────────

4️⃣ COMBINED SEQUENCES
   Sequence: Login Flow
   ───────────────────
   User: Click the email field
   Result: ✅ Email field focused

   User: Type: user@example.com
   Result: ✅ Email typed

   User: Click the password field
   Result: ✅ Password field focused

   User: Type: SecurePass123
   Result: ✅ Password typed

   User: Click the login button
   Result: ✅ Login clicked

   User: Wait for navigation
   Result: ✅ Logged in successfully

   ───────────────────

   Sequence: Form Filling
   ───────────────────
   User: Click the name field
   Result: ✅ Name field focused

   User: Type: John Doe
   Result: ✅ Name entered

   User: Click the address field
   Result: ✅ Address field focused

   User: Type: 123 Main Street
   Result: ✅ Address entered

   User: Click the submit button
   Result: ✅ Form submitted
"""

# ═════════════════════════════════════════════════════════════════════════════
# SOCIAL MEDIA EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

SOCIAL_MEDIA_EXAMPLES = """
📍 SOCIAL MEDIA POSTING
────────────────────────────────────────────────────────────────────────

Prerequisites: Logged into social media accounts
Demon Mode: Recommended for autonomous posting

────────────────────────────────────────────────────────────────────────

1️⃣ FACEBOOK POSTING
   User: Post on Facebook: Hello everyone! 👋
   Expected: ✅ SUCCESS (with permission)
   Result: Post published on Facebook

   User: Share: Check this out on Facebook
   Expected: ✅ SUCCESS
   Result: Post published

   User: Facebook post: Great day today! #awesome
   Expected: ✅ SUCCESS
   Result: Post with hashtag published

   Advanced:
   User: Post on Facebook: Check out https://example.com #news #update
   Expected: ✅ SUCCESS
   Result: Post with link and hashtags

────────────────────────────────────────────────────────────────────────

2️⃣ TWITTER / X POSTING
   User: Tweet: Hello Twitter! #awesome
   Expected: ✅ SUCCESS (with permission)
   Result: Tweet posted

   User: Post on Twitter: New update available #software
   Expected: ✅ SUCCESS
   Result: Tweet published

   User: Twitter: Just launched version 2.0! 🚀
   Expected: ✅ SUCCESS
   Result: Tweet with emoji posted

   Advanced:
   User: Tweet: Check out https://t.co/xxxxx #trending #news
   Expected: ✅ SUCCESS
   Result: Tweet with URL posted

────────────────────────────────────────────────────────────────────────

3️⃣ INSTAGRAM POSTING
   User: Post on Instagram: Amazing photo! 📸
   Expected: ✅ SUCCESS (with permission)
   Result: Post published on Instagram

   User: Share: Instagram update #photooftheday
   Expected: ✅ SUCCESS
   Result: Post with hashtag published

   User: Instagram post: Beautiful sunset today! 🌅
   Expected: ✅ SUCCESS
   Result: Post published

   Note: Instagram posting may require image upload handling

────────────────────────────────────────────────────────────────────────

4️⃣ LINKEDIN POSTING
   User: Post on LinkedIn: Excited to announce new project!
   Expected: ✅ SUCCESS (with permission)
   Result: Post published on LinkedIn

   User: Share: LinkedIn professional update
   Expected: ✅ SUCCESS
   Result: Post published

   User: LinkedIn: Looking forward to this opportunity #career
   Expected: ✅ SUCCESS
   Result: Post with hashtag published

   Professional Examples:
   User: LinkedIn: Announcing the launch of [Product] #excited #startup
   Expected: ✅ SUCCESS
   Result: Professional post published

────────────────────────────────────────────────────────────────────────

5️⃣ BATCH POSTING (Demon Mode Required)
   Setup:
   User: Enable demon mode
   Result: 🔴 DEMON MODE ACTIVATED

   Execute:
   User: Post on Facebook: Update from JARVIS #automated
   Result: ✅ SUCCESS - Facebook posted

   User: Tweet: Same message for Twitter #automated
   Result: ✅ SUCCESS - Twitter posted

   User: Post on LinkedIn: Professional announcement #automated
   Result: ✅ SUCCESS - LinkedIn posted

   All posts executed without permission requests!

────────────────────────────────────────────────────────────────────────

6️⃣ ERROR HANDLING
   Scenario: Not logged into account
   User: Post on Facebook: Hello!
   Result: ❌ FAILED - Need to be logged in
   Solution: Log in manually, then retry

   Scenario: Network error
   User: Tweet: Hello Twitter!
   Result: ❌ FAILED - Network connection error
   Solution: Check internet, retry

   Scenario: Rate limited
   User: Post on Facebook: Too many posts!
   Result: ❌ FAILED - Rate limited by platform
   Solution: Wait before posting again
"""

# ═════════════════════════════════════════════════════════════════════════════
# INTERFACE ANALYSIS EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

INTERFACE_ANALYSIS_EXAMPLES = """
📍 INTERFACE ANALYSIS & SCREEN READING
────────────────────────────────────────────────────────────────────────

Prerequisites: Vision mode active ("Go vision")

────────────────────────────────────────────────────────────────────────

1️⃣ QUICK SCREEN SUMMARY
   User: What do you see?
   Expected: ✅ SUCCESS
   Result: Quick summary of visible interface:
           - Current app/website
           - Main visible content
           - Key buttons/links
           - Input fields present

   User: Analyze the screen
   Expected: ✅ SUCCESS
   Result: Quick interface overview

   User: Show the interface
   Expected: ✅ SUCCESS
   Result: Current screen analysis

────────────────────────────────────────────────────────────────────────

2️⃣ DETAILED ANALYSIS
   User: What do you see in detail?
   Expected: ✅ SUCCESS
   Result: Comprehensive analysis including:
           - All UI elements
           - Text content (OCR extracted)
           - Buttons and their labels
           - Form fields and labels
           - Links and clickable elements
           - Images and media
           - Layout structure
           - Accessibility info

   User: Detailed analysis
   Expected: ✅ SUCCESS
   Result: Full interface breakdown

   User: Expanded interface info
   Expected: ✅ SUCCESS
   Result: Complete details

────────────────────────────────────────────────────────────────────────

3️⃣ CONTEXT EXTRACTION
   User: What do you see?
   Result: Example output:
           📊 **Current Interface**
           
           App: Google Chrome
           URL: https://example.com
           
           Visible Elements:
           - Search box (empty)
           - Login button (top right)
           - "Get Started" link
           - Product features list
           - Footer with links

           Ready for: Clicking, typing, scrolling

────────────────────────────────────────────────────────────────────────

4️⃣ REAL-TIME OBSERVATION
   User: What do you see?
   Result: Shows current page

   User: Scroll down
   Result: Page scrolls

   User: What do you see now?
   Result: Shows new section after scroll

   User: Click the login button
   Result: Login clicked

   User: What appears?
   Result: Shows login form elements

────────────────────────────────────────────────────────────────────────

5️⃣ MEMORY & COMPARISON
   User: What changed?
   Result: JARVIS compares current screen with previous:
           - New elements appeared
           - Elements disappeared
           - Layout changed
           - Content updated

   User: What's different?
   Result: Detailed change analysis

────────────────────────────────────────────────────────────────────────

6️⃣ ACCESSIBILITY ANALYSIS
   User: Detailed analysis of the interface
   Result: Includes:
           - All interactive elements
           - Text labels and descriptions
           - Navigation structure
           - Form fields and validation
           - Alt text for images
           - Color contrast info
"""

# ═════════════════════════════════════════════════════════════════════════════
# PERMISSION EXAMPLES
# ═════════════════════════════════════════════════════════════════════════════

PERMISSION_EXAMPLES = """
📍 PERMISSION MANAGEMENT
────────────────────────────────────────────────────────────────────────

Default Mode: QUERY (ask before every action)

────────────────────────────────────────────────────────────────────────

1️⃣ QUERY MODE (Default - Ask Every Time)
   User: Post on Facebook: Hello!
   JARVIS: ⚠️ Permission required to post on facebook
           Say 'Allow' or 'Do it' to execute

   User: Allow
   JARVIS: ✅ Permission granted
           ✅ Posted successfully

   User: Post on Twitter: Hi!
   JARVIS: ⚠️ Permission required to post on twitter
           (Asks again - each task needs approval)

────────────────────────────────────────────────────────────────────────

2️⃣ GRANT PERSISTENT PERMISSION
   User: Grant permission for JavaScript
   JARVIS: ✅ Permission granted for JavaScript (PERSISTENT)
           All JavaScript will execute without asking

   User: Run JavaScript: return 2 + 2
   JARVIS: ✅ Executed (no permission dialog)
           Result: 4

   User: Execute: Math.random()
   JARVIS: ✅ Executed (no permission dialog)
           Result: 0.xyz

────────────────────────────────────────────────────────────────────────

3️⃣ GRANT PERMISSION FOR SOCIAL MEDIA
   User: Grant permission for Facebook
   JARVIS: ✅ Permission granted for social posting

   User: Post on Facebook: Hello!
   JARVIS: ✅ Posted (no permission dialog)

   User: Post on Twitter: Hi!
   JARVIS: ⚠️ Permission required for Twitter
           (Twitter separate platform)

   User: Allow social for all
   JARVIS: ✅ All social media approved

────────────────────────────────────────────────────────────────────────

4️⃣ REVOKE PERMISSIONS
   User: Revoke JavaScript permission
   JARVIS: ✅ JavaScript permissions revoked
           Back to QUERY mode for JavaScript

   User: Revoke all permissions
   JARVIS: ✅ All permissions revoked
           Back to QUERY for everything

   User: Revoke Facebook access
   JARVIS: ✅ Facebook posting permission revoked

────────────────────────────────────────────────────────────────────────

5️⃣ CHECK CURRENT PERMISSIONS
   User: What permissions do I have?
   JARVIS: Current Permissions:
           - JavaScript: QUERY (needs approval)
           - AppleScript: QUERY (needs approval)
           - Social Media: PERSISTENT (approved)
           - Screen Interaction: QUERY (needs approval)
           - Demon Mode: DISABLED

────────────────────────────────────────────────────────────────────────

6️⃣ AUDIT PERMISSIONS
   User: Show permission history
   JARVIS: Permission Audit:
           - Granted: JavaScript (2 days ago)
           - Granted: Social Media (1 day ago)
           - Revoked: All permissions (2 hours ago)
           - Current: Back to QUERY mode
"""

# ═════════════════════════════════════════════════════════════════════════════
# MAIN EXAMPLES DISPLAY
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("JARVIS AUTONOMOUS TASK EXECUTION - COMPLETE EXAMPLES")
    print("=" * 80)
    
    examples = {
        "Demon Mode": DEMON_MODE_EXAMPLES,
        "JavaScript": JAVASCRIPT_EXAMPLES,
        "AppleScript": APPLESCRIPT_EXAMPLES,
        "Screen Interaction": SCREEN_INTERACTION_EXAMPLES,
        "Social Media": SOCIAL_MEDIA_EXAMPLES,
        "Interface Analysis": INTERFACE_ANALYSIS_EXAMPLES,
        "Permissions": PERMISSION_EXAMPLES,
    }
    
    print("\n📚 EXAMPLE CATEGORIES:\n")
    for idx, (category, _) in enumerate(examples.items(), 1):
        print(f"   {idx}. {category}")
    
    print("\n" + "=" * 80)
    print("\nTo view examples, copy the content above and read through each section.")
    print("\nQuick Start:")
    print("  1. Enable demon mode: 'Enable demon mode'")
    print("  2. Try a command: 'Run JavaScript: return 2 + 2'")
    print("  3. Post socially: 'Post on Facebook: Hello!'")
    print("  4. Interact with screen: 'Click the button'")
    print("  5. Analyze interface: 'What do you see?'")
    print("\n" + "=" * 80)
