#!/usr/bin/env python3
"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    JARVIS AUTONOMOUS TRAINING RUNNER                      ║
║          Train JARVIS for Production-Level Autonomous Operation           ║
║════════════════════════════════════════════════════════════════════════════╝

Usage:
  python run_jarvis_autonomous_training.py

This script will:
1. Initialize JARVIS brain
2. Run comprehensive diagnostics
3. Train all autonomous systems
4. Assess production readiness
5. Generate detailed report
"""

import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Try to import with error handling
try:
    from utils.logger import get_logger
    logger = get_logger("JARVIS.AutonomousTrainingRunner")
except Exception as e:
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("JARVIS.AutonomousTrainingRunner")
    logger.warning(f"Using fallback logger: {e}")


async def main():
    """Main autonomous training runner"""
    
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "JARVIS AUTONOMOUS TRAINING SYSTEM".center(78) + "║")
    print("║" + "Production-Level AI Agentic AI Training".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    try:
        # STEP 1: Initialize JARVIS Brain
        print("🧠 Initializing JARVIS Brain...")
        try:
            from core.brain import JarvisBrain
            brain = JarvisBrain()
            logger.info("✅ JARVIS Brain initialized successfully")
            print("✅ JARVIS Brain initialized\n")
        except Exception as e:
            print(f"❌ Failed to initialize brain: {e}")
            logger.error(f"Brain init failed: {e}")
            return 1
        
        # STEP 2: Initialize Autonomous Trainer
        print("🎓 Initializing Autonomous Training System...")
        try:
            from core.jarvis_autonomous_training import JarvisAutonomousTrainer
            trainer = JarvisAutonomousTrainer(brain_ref=brain)
            logger.info("✅ Autonomous Trainer initialized")
            print("✅ Autonomous Training System ready\n")
        except Exception as e:
            print(f"❌ Failed to initialize trainer: {e}")
            logger.error(f"Trainer init failed: {e}")
            return 1
        
        # STEP 3: Run Complete Training Cycle
        print("🚀 Starting complete autonomous training cycle...\n")
        print("─" * 80)
        print("TRAINING PHASES:")
        print("  1. System Validation (Checking all 54 skills)")
        print("  2. Work Analysis (Analyzing execution patterns)")
        print("  3. Learning Cycles (Learning from operations)")
        print("  4. Optimization (Optimizing for production)")
        print("  5. Deployment Assessment (Verifying production readiness)")
        print("─" * 80 + "\n")
        
        try:
            report = await trainer.run_complete_training_cycle()
            print("\n✅ Training cycle completed successfully!\n")
        except Exception as e:
            print(f"❌ Training cycle failed: {e}")
            logger.error(f"Training cycle failed: {e}")
            return 1
        
        # STEP 4: Print Summary
        print("═" * 80)
        print("🎯 TRAINING SUMMARY")
        print("═" * 80)
        
        if report:
            print(f"Overall Score: {report.overall_score:.1f}/100")
            print(f"Autonomy Level: {report.autonomy_level.value.upper()}")
            print(f"Ready for Production: {'✅ YES' if report.ready_for_production else '❌ NO'}")
            print(f"Critical Issues: {len(report.critical_issues)}")
            print(f"Recommendations: {len(report.recommendations)}")
            
            if report.training_summary:
                print(f"\nTraining Statistics:")
                print(f"  - Training Sessions: {report.training_summary.get('training_sessions', 0)}")
                print(f"  - Total Duration: {report.training_summary.get('total_duration_minutes', 0):.1f} min")
                avg_improvement = report.training_summary.get('average_improvement', 0)
                print(f"  - Avg Accuracy Improvement: +{avg_improvement:.1%}")
                print(f"  - Samples Processed: {report.training_summary.get('total_samples_processed', 0):,}")
            
            print("\n" + "═" * 80)
            
            # STEP 5: Print Action Items
            if not report.ready_for_production:
                print("\n⚠️  ACTION ITEMS FOR PRODUCTION READINESS:")
                print("─" * 80)
                
                if report.critical_issues:
                    print("Critical Issues to Fix:")
                    for issue in report.critical_issues:
                        print(f"  🚨 {issue}")
                
                if report.recommendations:
                    print("\nRecommendations:")
                    for i, rec in enumerate(report.recommendations[:5], 1):
                        print(f"  {i}. {rec}")
            else:
                print("\n✅ JARVIS IS PRODUCTION READY!")
                print("─" * 80)
                print("🚀 Your AI is fully trained and autonomous!")
                print("   - All systems operational")
                print("   - Ready for real-world autonomous tasks")
                print("   - Continuous learning enabled")
                print("   - 24/7 autonomous operation capability")
            
            print("\n" + "═" * 80)
            print(f"✨ Training completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("═" * 80 + "\n")
            
            # Save report summary
            try:
                reports_dir = Path(__file__).parent / 'reports'
                reports_dir.mkdir(exist_ok=True)
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                report_file = reports_dir / f'jarvis_training_report_{timestamp}.txt'
                
                with open(report_file, 'w') as f:
                    f.write(f"JARVIS AUTONOMOUS TRAINING REPORT\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 80 + "\n\n")
                    f.write(f"Overall Score: {report.overall_score:.1f}/100\n")
                    f.write(f"Autonomy Level: {report.autonomy_level.value.upper()}\n")
                    f.write(f"Production Ready: {report.ready_for_production}\n")
                    f.write(f"\nCritical Issues: {len(report.critical_issues)}\n")
                    f.write(f"Recommendations: {len(report.recommendations)}\n")
                
                print(f"📊 Report saved to: {report_file}\n")
            except Exception as e:
                logger.warning(f"Could not save report: {e}")
            
            return 0 if report.ready_for_production else 1
        else:
            print("❌ No report generated")
            return 1
    
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        logger.error(f"Training failed: {e}", exc_info=True)
        import traceback
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)

