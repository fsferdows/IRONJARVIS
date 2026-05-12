import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.deploy_adapters import DeployManager

def main():
    dm = DeployManager()
    
    # 1. Test URL extraction
    dummy_stdout = "Deploying to Vercel... \n Uploading 44 files... \n Success! https://demo-project-randomhash.vercel.app [1.2s]"
    
    print("--- Simulating CLI Stdout Parsing ---")
    url = dm._extract_url(dummy_stdout, "vercel")
    print(f"Extracted: {url}")
    
    # 2. Test Deploy Vercel (will hit the fallback since Vercel CLI is not assumed globally installed)
    print("\n--- Executing Deploy Adapter Engine ---")
    res = dm.deploy_vercel("/tmp/fake_project", "REQ-1234", "chat_77", "usr_99")
    print(res["message"])

if __name__ == "__main__":
    main()
