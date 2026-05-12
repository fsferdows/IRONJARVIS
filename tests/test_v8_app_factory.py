import asyncio
from core.app_factory import AppFactory
from core.spec_pipeline import SpecPipeline

def run_sim():
    print("Testing App Factory:")
    sp = SpecPipeline()
    af = AppFactory()
    
    spec = sp.run_guided_auto("Build a delivery marketplace")
    
    # Enable Mobile
    mob = af.enable_mobile_app("test_proj", spec)
    print(af.format_preview(mob))
    
    # Store Audit
    print("\n" + af.check_compliance("test_proj"))
    
    # Build
    print("\n" + af.generate_build_instructions("ios"))
    
run_sim()
