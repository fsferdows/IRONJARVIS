import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ui_engine import UIEngine

def main():
    ui = UIEngine()
    
    # 1. Preview default UI
    print(ui.generate_ui_preview("demo_dashboard", "emerald", "dynamic"))
    
    # 2. Test patching plan logic (static -> next.js)
    plan = ui.generate_redesign_plan(["index.html", "style.css", "main.js"])
    print("\n--- Redeploy Strategy ---")
    print(f"Files to nuke: {plan['files_to_delete']}")
    print(f"Next.js App to scaffold: {plan['files_to_create']}")
    print(f"Components to build: {plan['components_to_scaffold']}")

if __name__ == "__main__":
    main()
