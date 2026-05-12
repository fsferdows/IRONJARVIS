"""
Pipeline Reviewer (Execution Pipeline - Stage 4)
================================================
Evaluates the outcome of an executed plan.
Determines if execution succeeded. If errors occurred,
it can either retry the step, ask the LLM for a self-healing plan,
or abort and return the final report to the user.

Replaces the ad-hoc retry loops scattered in mission_control and self_heal.

Usage:
    reviewer = PipelineReviewer()
    final_result = reviewer.evaluate(execution_result)
"""

from typing import Dict, Any
from utils.logger import get_logger
from core.service_registry import ServiceRegistry

logger = get_logger(__name__)


class PipelineReviewer:
    """
    Stage 4 of the Execution Pipeline.
    Evaluates execution history, determines success, and triggers healing if needed.
    """
    
    def __init__(self):
        self.registry = ServiceRegistry.get()
        logger.info("🧐 Pipeline Reviewer online.")

    def evaluate(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the execution history and decide whether to heal or finish.
        
        Args:
            execution_result: The dict returned by the Executor.
        
        Returns:
            The finalized result to send to the user.
        """
        logger.info("🧐 Reviewer evaluating execution trace...")
        
        success = execution_result.get("success", False)
        history = execution_result.get("history", [])
        
        if success:
            logger.info("🧐 Reviewer: All steps succeeded.")
            
            # Extract just the last meaningful output to speak, or a short summary.
            # We don't want JARVIS rambling over voice.
            last_output = history[-1].get("result", {}).get("output", "") if history else ""
            
            if last_output and len(str(last_output)) < 150:
                final_message = f"Task completed successfully: {last_output}"
            else:
                final_message = "Task completed successfully, Boss."
            
            execution_result["final_message"] = final_message
            return execution_result
            
        # If failed, identify the failure
        logger.warning("🧐 Reviewer: Errors detected in execution.")
        failed_step = next((h for h in history if not h.get("success")), None)
        
        if failed_step:
            step_desc = failed_step.get("step", {}).get("description", "Unknown Step")
            error_msg = failed_step.get("error", failed_step.get("result", {}).get("error", "Unknown Error"))
            
            logger.warning(f"🧐 Reviewer: Failed at '{step_desc}' -> {error_msg}")
            
            # Here we integrate Immune System / Self Healer if it exists
            brain = self.registry.get_service("brain")
            if brain and hasattr(brain, "self_heal") and hasattr(brain.self_heal, "immune"):
                immune = brain.self_heal.immune
                if immune:
                    try:
                        logger.info("🧐 Reviewer: Triggering Immune System for self-healing.")
                        immune.heal_error(Exception(error_msg), context=f"Execution pipeline failure on: {step_desc}")
                    except Exception as e:
                        logger.error(f"🧐 Reviewer: Healing threw exception: {e}")

            execution_result["final_message"] = f"Task failed at step '{step_desc}' due to error: {error_msg}."
        else:
            execution_result["final_message"] = "Task failed, but I couldn't isolate the failing step."
            
        return execution_result
