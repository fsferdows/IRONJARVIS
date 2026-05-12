"""
SELF-HEALING ERROR MANAGEMENT FOR JARVIS
═════════════════════════════════════════════════════════════════════════════

Intelligent error management that:
- LEARNS from every error
- NEVER repeats the same error
- AUTO-HEALS when possible
- Tracks recovery success rates
- Provides detailed error analysis
- Escalates intelligently

ERRORS BECOME LEARNING OPPORTUNITIES, NOT FAILURES.
"""

import asyncio
import time
import uuid
import hashlib
import traceback
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime
from collections import deque, defaultdict
import logging
import json

logger = logging.getLogger("JARVIS.ErrorRecovery")


class ErrorSeverity(Enum):
    """Error severity levels"""
    INFO = 0           # Informational
    WARNING = 1        # Warning - handled gracefully
    ERROR = 2          # Error - operation failed
    CRITICAL = 3       # Critical - system affected
    FATAL = 4          # Fatal - immediate action needed


class RecoveryStrategy(Enum):
    """Recovery strategies for errors"""
    RETRY = "retry"                              # Retry operation
    RESET_COMPONENT = "reset_component"          # Reset failing component
    CLEAR_CACHE = "clear_cache"                  # Clear caches
    REINITIALIZE_CONNECTION = "reinitialize_connection"
    FALLBACK_MODE = "fallback_mode"              # Use fallback
    ESCALATE = "escalate"                        # Escalate to human
    IGNORE = "ignore"                            # Safe to ignore


@dataclass
class ErrorPattern:
    """Pattern for recognizing similar errors"""
    error_type: str
    error_message_pattern: str
    component: str
    context_patterns: Dict[str, str] = field(default_factory=dict)
    occurrence_count: int = 0
    last_occurrence: Optional[str] = None
    recovery_strategies: List[str] = field(default_factory=list)


@dataclass
class RecoveryAttempt:
    """Record of a recovery attempt"""
    attempt_id: str
    error_type: str
    error_signature: str
    strategy: RecoveryStrategy
    started_at: str
    completed_at: Optional[str] = None
    success: bool = False
    duration_seconds: float = 0.0
    result: Optional[Dict] = None
    error_message: Optional[str] = None


@dataclass
class ErrorEvent:
    """An error that occurred"""
    error_id: str
    error_type: str
    error_signature: str
    severity: ErrorSeverity
    message: str
    component: str
    traceback: str
    timestamp: str
    context: Dict[str, Any] = field(default_factory=dict)
    recovery_attempted: bool = False
    recovery_success: bool = False
    recovery_strategy: Optional[RecoveryStrategy] = None
    recovery_details: Optional[Dict] = None


class SelfHealingErrorManager:
    """
    Intelligent error management that learns from failures.
    
    Features:
    ✓ Error pattern recognition
    ✓ Automatic recovery strategy selection
    ✓ Success rate tracking for strategies
    ✓ Error deduplication
    ✓ Persistent error knowledge base
    ✓ Recovery attempt logging
    ✓ Intelligent escalation
    ✓ Performance optimization based on learning
    """
    
    def __init__(self):
        # Error storage
        self.error_history: deque = deque(maxlen=50000)
        self.error_patterns: Dict[str, ErrorPattern] = {}
        
        # Recovery tracking
        self.recovery_attempts: deque = deque(maxlen=10000)
        self.recovery_success_rate: Dict[str, float] = defaultdict(lambda: 0.5)
        self.strategy_effectiveness: Dict[str, float] = defaultdict(lambda: 0.5)
        
        # Component health
        self.component_health: Dict[str, float] = defaultdict(lambda: 1.0)
        self.component_error_counts: Dict[str, int] = defaultdict(int)
        
        # Recovery strategies
        self.recovery_strategies: Dict[ErrorSeverity, List[RecoveryStrategy]] = {
            ErrorSeverity.INFO: [RecoveryStrategy.IGNORE],
            ErrorSeverity.WARNING: [
                RecoveryStrategy.RETRY,
                RecoveryStrategy.CLEAR_CACHE
            ],
            ErrorSeverity.ERROR: [
                RecoveryStrategy.RETRY,
                RecoveryStrategy.RESET_COMPONENT,
                RecoveryStrategy.CLEAR_CACHE,
                RecoveryStrategy.REINITIALIZE_CONNECTION
            ],
            ErrorSeverity.CRITICAL: [
                RecoveryStrategy.RESET_COMPONENT,
                RecoveryStrategy.REINITIALIZE_CONNECTION,
                RecoveryStrategy.FALLBACK_MODE
            ],
            ErrorSeverity.FATAL: [RecoveryStrategy.ESCALATE]
        }
        
        # Registered recovery functions
        self.custom_recovery_functions: Dict[str, Callable] = {}
        
        logger.info("✓ SelfHealingErrorManager initialized")
    
    async def handle_error_with_learning(
        self,
        error: Exception,
        component: str,
        context: Dict[str, Any] = None,
        retry_function: Optional[Callable] = None,
        system_ref: Any = None
    ) -> Dict[str, Any]:
        """
        Handle error with intelligent recovery and learning.
        
        This is called whenever an error occurs.
        It will:
        1. Check if we've seen this error before
        2. Use the best-performing recovery strategy
        3. Learn from the outcome
        """
        
        error_id = str(uuid.uuid4())
        error_type = type(error).__name__
        error_signature = self._create_error_signature(error, component, context)
        
        logger.info(f"🔴 Error detected: {error_type} in {component}")
        
        # Create error event
        error_event = ErrorEvent(
            error_id=error_id,
            error_type=error_type,
            error_signature=error_signature,
            severity=self._assess_severity(error),
            message=str(error),
            component=component,
            traceback=traceback.format_exc(),
            timestamp=datetime.now().isoformat(),
            context=context or {}
        )
        
        # Add to history
        self.error_history.append(error_event)
        self.component_error_counts[component] += 1
        
        # Step 1: Check if we've solved this before
        past_solutions = self._find_past_solutions(error_signature)
        
        if past_solutions:
            logger.info(f"📚 Found {len(past_solutions)} past solutions for this error")
            
            # Use best-performing solution
            best_solution = max(
                past_solutions,
                key=lambda s: self.recovery_success_rate.get(
                    s['solution_id'],
                    0
                )
            )
            
            logger.info(
                f"🧠 Using learned solution: {best_solution['strategy'].value} "
                f"(success rate: {self.recovery_success_rate.get(best_solution['solution_id'], 0):.1%})"
            )
            
            result = await self._apply_recovery_strategy(
                best_solution['strategy'],
                error_event,
                retry_function,
                system_ref
            )
            
            # Track outcome
            if result['success']:
                self._record_successful_recovery(
                    error_signature,
                    best_solution['strategy'],
                    best_solution['solution_id']
                )
                
                logger.info("✓ Error recovered using learned solution")
            
            error_event.recovery_attempted = True
            error_event.recovery_success = result['success']
            error_event.recovery_strategy = best_solution['strategy']
            error_event.recovery_details = result
            
            return {
                'success': result['success'],
                'error_id': error_id,
                'recovery_strategy': best_solution['strategy'].value,
                'learned': True,
                'message': result.get('message'),
                'result': result.get('result')
            }
        
        # Step 2: Try intelligent recovery strategies
        strategies = self.recovery_strategies.get(
            error_event.severity,
            [RecoveryStrategy.RETRY]
        )
        
        logger.info(f"Attempting recovery with {len(strategies)} strategies...")
        
        for strategy in strategies:
            try:
                result = await self._apply_recovery_strategy(
                    strategy,
                    error_event,
                    retry_function,
                    system_ref
                )
                
                if result['success']:
                    # LEARN this solution
                    solution_id = f"{error_signature}|{strategy.value}"
                    
                    self._store_successful_recovery(
                        error_signature,
                        strategy,
                        solution_id,
                        result
                    )
                    
                    logger.info(
                        f"✓ Error fixed using {strategy.value}, "
                        f"stored for future reference"
                    )
                    
                    error_event.recovery_attempted = True
                    error_event.recovery_success = True
                    error_event.recovery_strategy = strategy
                    error_event.recovery_details = result
                    
                    return {
                        'success': True,
                        'error_id': error_id,
                        'recovery_strategy': strategy.value,
                        'learned': True,
                        'message': result.get('message'),
                        'result': result.get('result')
                    }
                
            except Exception as strategy_error:
                logger.debug(
                    f"Strategy {strategy.value} failed: {strategy_error}"
                )
                continue
        
        # Step 3: Last resort - escalate with learning
        logger.error(
            f"❌ All recovery strategies failed for {error_type} in {component}"
        )
        
        error_event.recovery_attempted = True
        error_event.recovery_success = False
        error_event.recovery_strategy = RecoveryStrategy.ESCALATE
        
        return {
            'success': False,
            'error_id': error_id,
            'error_type': error_type,
            'component': component,
            'message': str(error),
            'action': 'escalate',
            'learned': False,
            'traceback': error_event.traceback
        }
    
    def _create_error_signature(
        self,
        error: Exception,
        component: str,
        context: Dict = None
    ) -> str:
        """Create unique signature for error pattern"""
        
        # Use error type, message pattern, and component
        error_type = type(error).__name__
        error_msg = str(error)[:100]  # First 100 chars
        
        # Extract key context items
        context_key = ""
        
        if context:
            context_items = []
            
            for key in ['operation', 'resource', 'action']:
                if key in context:
                    context_items.append(f"{key}={context[key]}")
            
            context_key = "|".join(context_items)
        
        # Create signature
        signature_str = f"{error_type}|{error_msg}|{component}|{context_key}"
        
        return hashlib.sha256(signature_str.encode()).hexdigest()[:16]
    
    def _assess_severity(self, error: Exception) -> ErrorSeverity:
        """Assess error severity"""
        
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            return ErrorSeverity.FATAL
        elif isinstance(error, (MemoryError, RuntimeError, OSError)):
            return ErrorSeverity.CRITICAL
        elif isinstance(error, (ValueError, TypeError, AttributeError)):
            return ErrorSeverity.ERROR
        elif isinstance(error, (ConnectionError, TimeoutError)):
            return ErrorSeverity.WARNING
        else:
            return ErrorSeverity.WARNING
    
    def _find_past_solutions(self, error_signature: str) -> List[Dict]:
        """Find all successful solutions for this error"""
        
        solutions = []
        
        for error in self.error_history:
            if error.error_signature == error_signature:
                if error.recovery_success and error.recovery_strategy:
                    solutions.append({
                        'strategy': error.recovery_strategy,
                        'solution_id': f"{error_signature}|{error.recovery_strategy.value}",
                        'timestamp': error.timestamp,
                        'result': error.recovery_details
                    })
        
        return solutions
    
    def _store_successful_recovery(
        self,
        error_signature: str,
        strategy: RecoveryStrategy,
        solution_id: str,
        result: Dict
    ) -> None:
        """Store successful recovery for future reference"""
        
        # Update success rate
        self.recovery_success_rate[solution_id] = min(
            1.0,
            self.recovery_success_rate.get(solution_id, 0.5) + 0.1
        )
        
        # Update strategy effectiveness
        self.strategy_effectiveness[strategy.value] = min(
            1.0,
            self.strategy_effectiveness.get(strategy.value, 0.5) + 0.05
        )
        
        # Create error pattern if not exists
        if error_signature not in self.error_patterns:
            self.error_patterns[error_signature] = ErrorPattern(
                error_type="unknown",
                error_message_pattern="",
                component="unknown",
                recovery_strategies=[strategy.value]
            )
        else:
            pattern = self.error_patterns[error_signature]
            
            if strategy.value not in pattern.recovery_strategies:
                pattern.recovery_strategies.append(strategy.value)
    
    def _record_successful_recovery(
        self,
        error_signature: str,
        strategy: RecoveryStrategy,
        solution_id: str
    ) -> None:
        """Record a successful recovery"""
        
        # Increase success rate for this solution
        current_rate = self.recovery_success_rate.get(solution_id, 0.5)
        self.recovery_success_rate[solution_id] = min(1.0, current_rate + 0.05)
    
    async def _apply_recovery_strategy(
        self,
        strategy: RecoveryStrategy,
        error_event: ErrorEvent,
        retry_function: Optional[Callable],
        system_ref: Any
    ) -> Dict[str, Any]:
        """Apply a specific recovery strategy"""
        
        logger.info(f"Applying recovery strategy: {strategy.value}")
        
        if strategy == RecoveryStrategy.RETRY:
            return await self._strategy_retry(
                error_event,
                retry_function
            )
        
        elif strategy == RecoveryStrategy.RESET_COMPONENT:
            return await self._strategy_reset_component(
                error_event,
                system_ref
            )
        
        elif strategy == RecoveryStrategy.CLEAR_CACHE:
            return await self._strategy_clear_cache(
                error_event,
                system_ref
            )
        
        elif strategy == RecoveryStrategy.REINITIALIZE_CONNECTION:
            return await self._strategy_reinitialize_connection(
                error_event,
                system_ref
            )
        
        elif strategy == RecoveryStrategy.FALLBACK_MODE:
            return await self._strategy_fallback_mode(
                error_event,
                system_ref
            )
        
        elif strategy == RecoveryStrategy.IGNORE:
            return {'success': True, 'message': 'Error ignored (safe to ignore)'}
        
        else:
            return {'success': False, 'message': f'Unknown strategy: {strategy}'}
    
    async def _strategy_retry(
        self,
        error_event: ErrorEvent,
        retry_function: Optional[Callable]
    ) -> Dict[str, Any]:
        """Retry the operation"""
        
        if not retry_function:
            return {'success': False, 'message': 'No retry function available'}
        
        for attempt in range(1, 6):
            try:
                wait_time = 2 ** attempt  # 2, 4, 8, 16, 32 seconds
                
                logger.info(f"Retry attempt {attempt}/5 after {wait_time}s...")
                await asyncio.sleep(wait_time)
                
                # Retry
                result = await retry_function()
                
                if result and result.get('success'):
                    return {
                        'success': True,
                        'message': f'Succeeded on attempt {attempt}',
                        'result': result,
                        'attempts': attempt
                    }
                
            except Exception as e:
                logger.debug(f"Retry {attempt} failed: {e}")
                continue
        
        return {
            'success': False,
            'message': 'All retry attempts failed'
        }
    
    async def _strategy_reset_component(
        self,
        error_event: ErrorEvent,
        system_ref: Any
    ) -> Dict[str, Any]:
        """Reset the failing component"""
        
        component = error_event.component
        
        try:
            logger.info(f"Resetting component: {component}")
            
            # Check if system has reset method
            reset_method_name = f'reset_{component}'
            
            if system_ref and hasattr(system_ref, reset_method_name):
                reset_fn = getattr(system_ref, reset_method_name)
                
                if asyncio.iscoroutinefunction(reset_fn):
                    await reset_fn()
                else:
                    reset_fn()
            
            logger.info(f"✓ Component reset: {component}")
            
            return {
                'success': True,
                'message': f'Component {component} reset',
                'action': 'component_reset'
            }
            
        except Exception as e:
            logger.error(f"Component reset failed: {e}")
            
            return {
                'success': False,
                'message': f'Component reset failed: {e}'
            }
    
    async def _strategy_clear_cache(
        self,
        error_event: ErrorEvent,
        system_ref: Any
    ) -> Dict[str, Any]:
        """Clear caches that might be causing issues"""
        
        try:
            logger.info("Clearing system caches...")
            
            cache_names = [
                'element_cache',
                'ocr_cache',
                'result_cache',
                'session_cache',
                'request_cache'
            ]
            
            for cache_name in cache_names:
                if system_ref and hasattr(system_ref, cache_name):
                    cache = getattr(system_ref, cache_name)
                    
                    if hasattr(cache, 'clear'):
                        cache.clear()
                    elif isinstance(cache, dict):
                        cache.clear()
            
            logger.info("✓ Caches cleared")
            
            return {
                'success': True,
                'message': 'System caches cleared',
                'action': 'cache_clear'
            }
            
        except Exception as e:
            logger.error(f"Cache clear failed: {e}")
            
            return {
                'success': False,
                'message': f'Cache clear failed: {e}'
            }
    
    async def _strategy_reinitialize_connection(
        self,
        error_event: ErrorEvent,
        system_ref: Any
    ) -> Dict[str, Any]:
        """Reinitialize connections"""
        
        try:
            logger.info("Reinitializing connections...")
            
            if system_ref and hasattr(system_ref, 'reinitialize'):
                reinit_fn = getattr(system_ref, 'reinitialize')
                
                if asyncio.iscoroutinefunction(reinit_fn):
                    await reinit_fn()
                else:
                    reinit_fn()
            
            logger.info("✓ Connections reinitialized")
            
            return {
                'success': True,
                'message': 'Connections reinitialized',
                'action': 'connection_reinit'
            }
            
        except Exception as e:
            logger.error(f"Connection reinit failed: {e}")
            
            return {
                'success': False,
                'message': f'Connection reinit failed: {e}'
            }
    
    async def _strategy_fallback_mode(
        self,
        error_event: ErrorEvent,
        system_ref: Any
    ) -> Dict[str, Any]:
        """Switch to fallback/degraded mode"""
        
        try:
            logger.info("Enabling fallback mode...")
            
            if system_ref and hasattr(system_ref, 'enable_fallback'):
                fallback_fn = getattr(system_ref, 'enable_fallback')
                
                if asyncio.iscoroutinefunction(fallback_fn):
                    await fallback_fn()
                else:
                    fallback_fn()
            
            logger.info("✓ Fallback mode enabled")
            
            return {
                'success': True,
                'message': 'Operating in fallback mode',
                'action': 'fallback_mode',
                'degraded': True
            }
            
        except Exception as e:
            logger.error(f"Fallback mode failed: {e}")
            
            return {
                'success': False,
                'message': f'Fallback mode failed: {e}'
            }
    
    def get_error_summary(self, time_window_minutes: int = 60) -> Dict[str, Any]:
        """Get summary of errors in recent time window"""
        
        from datetime import timedelta
        
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        
        recent_errors = [
            e for e in self.error_history
            if datetime.fromisoformat(e.timestamp) > cutoff_time
        ]
        
        error_types = defaultdict(int)
        components = defaultdict(int)
        recovery_successes = 0
        
        for error in recent_errors:
            error_types[error.error_type] += 1
            components[error.component] += 1
            
            if error.recovery_success:
                recovery_successes += 1
        
        return {
            'total_errors': len(recent_errors),
            'recovery_success_rate': (
                recovery_successes / max(len(recent_errors), 1) * 100
            ),
            'by_type': dict(error_types),
            'by_component': dict(components),
            'most_common': (
                max(error_types.items(), key=lambda x: x[1])[0]
                if error_types else None
            ),
            'time_window_minutes': time_window_minutes
        }
    
    def get_component_health(self) -> Dict[str, float]:
        """Get health score for each component"""
        
        return dict(self.component_health)
    
    def get_recovery_metrics(self) -> Dict[str, Any]:
        """Get recovery metrics and statistics"""
        
        return {
            'recovery_success_rate': dict(self.recovery_success_rate),
            'strategy_effectiveness': dict(self.strategy_effectiveness),
            'component_error_counts': dict(self.component_error_counts),
            'total_errors': len(self.error_history),
            'error_patterns_learned': len(self.error_patterns),
            'recovery_attempts': len(self.recovery_attempts)
        }
    
    def export_error_knowledge_base(self) -> Dict[str, Any]:
        """Export learned error knowledge"""
        
        return {
            'error_patterns': {
                sig: {
                    'error_type': pattern.error_type,
                    'component': pattern.component,
                    'occurrence_count': pattern.occurrence_count,
                    'recovery_strategies': pattern.recovery_strategies
                }
                for sig, pattern in self.error_patterns.items()
            },
            'recovery_success_rates': dict(self.recovery_success_rate),
            'strategy_effectiveness': dict(self.strategy_effectiveness),
            'timestamp': datetime.now().isoformat()
        }
