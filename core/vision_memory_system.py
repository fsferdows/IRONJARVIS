"""
JARVIS Vision Memory System
═════════════════════════════════════════════════════════════════════════════

Enables JARVIS to:
1. Continuously see and understand screen content
2. Remember what it sees across multiple frames (persistent memory)
3. Perform tasks based on visual understanding
4. Maintain context during screen monitoring
5. Switch between vision and blind modes on command

Features:
- Screen capture and analysis
- Visual memory with timestamps
- Change detection between frames
- Object tracking and recognition
- Task execution based on visual feedback
- Continuous monitoring mode
- Fallback to blind mode
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime, timedelta
import time
import json
import threading
from collections import deque
import logging
from abc import ABC, abstractmethod
import uuid

logger = logging.getLogger("JARVIS.VisionMemory")


# ═══════════════════════════════════════════════════════════════════════════
# VISION MODE ENUMS & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

class VisionMode(Enum):
    """Vision operational modes"""
    BLIND = "blind"                    # No screen monitoring
    PASSIVE = "passive"                # Monitoring but not acting
    ACTIVE = "active"                  # Monitoring and executing tasks
    CONTINUOUS = "continuous"          # Always monitoring, remembering everything


class ElementType(Enum):
    """Types of UI elements JARVIS can detect"""
    BUTTON = "button"
    TEXT_FIELD = "text_field"
    DROPDOWN = "dropdown"
    WINDOW = "window"
    MENU = "menu"
    TEXT = "text"
    IMAGE = "image"
    NOTIFICATION = "notification"
    DIALOG = "dialog"
    INPUT = "input"


@dataclass
class ScreenElement:
    """A visual element on the screen"""
    element_id: str
    element_type: ElementType
    label: str
    description: str
    location: Dict[str, float]  # {x, y, width, height}
    is_clickable: bool
    is_visible: bool
    confidence: float = 0.95
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScreenFrame:
    """A captured screen frame with visual analysis"""
    frame_id: str
    timestamp: str
    width: int
    height: int
    elements: List[ScreenElement] = field(default_factory=list)
    text_content: str = ""
    dominant_colors: List[str] = field(default_factory=list)
    detected_changes: List[str] = field(default_factory=list)
    scene_description: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    raw_image_path: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "frame_id": self.frame_id,
            "timestamp": self.timestamp,
            "width": self.width,
            "height": self.height,
            "elements": [asdict(e) for e in self.elements],
            "text_content": self.text_content,
            "dominant_colors": self.dominant_colors,
            "detected_changes": self.detected_changes,
            "scene_description": self.scene_description,
            "context": self.context
        }


@dataclass
class VisualMemoryEntry:
    """Entry in JARVIS's visual memory"""
    entry_id: str
    timestamp: str
    frame: ScreenFrame
    interpretation: str  # What JARVIS understood
    importance_score: float  # 0-1, how important to remember
    related_task: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    follow_up_actions: List[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════
# SCREEN CAPTURE & ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════

class ScreenCaptureEngine:
    """
    Captures screen content and analyzes it.
    Provides visual information to JARVIS.
    """
    
    def __init__(self, capture_interval: float = 2.0):
        """
        Initialize screen capture engine
        
        Args:
            capture_interval: Seconds between captures
        """
        self.capture_interval = capture_interval
        self.last_frame: Optional[ScreenFrame] = None
        self.capture_history: deque = deque(maxlen=100)
        self.lock = threading.Lock()
        self.is_capturing = False
    
    def capture_screen(self) -> ScreenFrame:
        """
        Capture current screen state
        
        Returns:
            ScreenFrame with detected elements and text
        """
        try:
            import pyautogui
            from PIL import ImageGrab
            import numpy as np
            
            # Capture screenshot
            screenshot = ImageGrab.grab()
            width, height = screenshot.size
            
            # Create frame
            frame = ScreenFrame(
                frame_id=f"frame_{uuid.uuid4().hex[:8]}",
                timestamp=datetime.now().isoformat(),
                width=width,
                height=height
            )
            
            # Analyze image
            self._analyze_image(screenshot, frame)
            
            # Detect changes from last frame
            if self.last_frame:
                frame.detected_changes = self._detect_changes(self.last_frame, frame)
            
            with self.lock:
                self.last_frame = frame
                self.capture_history.append(frame)
            
            return frame
        
        except Exception as e:
            logger.error(f"Screen capture failed: {e}")
            return self._create_empty_frame()
    
    def _analyze_image(self, image, frame: ScreenFrame) -> None:
        """Analyze image for elements and text"""
        try:
            # Try to use OCR if available
            self._extract_text(image, frame)
        except:
            logger.warning("OCR not available, skipping text extraction")
        
        # Detect UI elements (simplified)
        self._detect_elements(image, frame)
    
    def _extract_text(self, image, frame: ScreenFrame) -> None:
        """Extract text from screen using OCR"""
        try:
            import pytesseract
            
            # Extract text
            text = pytesseract.image_to_string(image)
            frame.text_content = text
        except:
            # Fallback: use system accessibility
            try:
                from pyobjc_framework_ApplicationServices import AXUIElementCreateSystemWide
                frame.text_content = "Screen content (accessibility mode)"
            except:
                pass
    
    def _detect_elements(self, image, frame: ScreenFrame) -> None:
        """Detect clickable UI elements on screen"""
        # This is a simplified version
        # In production, use computer vision or accessibility APIs
        
        try:
            from pyobjc_framework_AppKit import NSScreen
            
            # Get screen dimensions
            screen = NSScreen.mainScreen()
            if screen:
                frame.width = int(screen.frame().size.width)
                frame.height = int(screen.frame().size.height)
        except:
            pass
    
    def _detect_changes(self, prev_frame: ScreenFrame, curr_frame: ScreenFrame) -> List[str]:
        """Detect what changed between frames"""
        changes = []
        
        # Detect text changes
        if prev_frame.text_content != curr_frame.text_content:
            changes.append("Text content changed")
        
        # Detect new elements
        prev_labels = {e.label for e in prev_frame.elements}
        curr_labels = {e.label for e in curr_frame.elements}
        
        new_elements = curr_labels - prev_labels
        if new_elements:
            changes.append(f"New elements: {', '.join(new_elements)}")
        
        removed_elements = prev_labels - curr_labels
        if removed_elements:
            changes.append(f"Removed elements: {', '.join(removed_elements)}")
        
        return changes
    
    def _create_empty_frame(self) -> ScreenFrame:
        """Create empty frame when capture fails"""
        return ScreenFrame(
            frame_id=f"frame_{uuid.uuid4().hex[:8]}",
            timestamp=datetime.now().isoformat(),
            width=0,
            height=0,
            scene_description="Screen capture unavailable"
        )
    
    def get_recent_frames(self, count: int = 10) -> List[ScreenFrame]:
        """Get recent captured frames"""
        with self.lock:
            return list(self.capture_history)[-count:]


# ═══════════════════════════════════════════════════════════════════════════
# VISUAL MEMORY SYSTEM
# ═══════════════════════════════════════════════════════════════════════════

class VisualMemory:
    """
    JARVIS's persistent visual memory.
    Remembers what it sees across frames and sessions.
    """
    
    def __init__(self, max_entries: int = 1000):
        """
        Initialize visual memory
        
        Args:
            max_entries: Maximum entries to keep
        """
        self.memory: deque = deque(maxlen=max_entries)
        self.indexed_memory: Dict[str, List[VisualMemoryEntry]] = {}
        self.lock = threading.Lock()
        self.retention_days = 7
    
    def remember(
        self,
        frame: ScreenFrame,
        interpretation: str,
        importance: float = 0.5,
        task_id: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> VisualMemoryEntry:
        """
        Store visual information in memory
        
        Args:
            frame: Screen frame to remember
            interpretation: JARVIS's understanding of the frame
            importance: Importance score (0-1)
            task_id: Associated task if any
            tags: Tags for organization
        
        Returns:
            VisualMemoryEntry
        """
        entry = VisualMemoryEntry(
            entry_id=f"vmem_{uuid.uuid4().hex[:8]}",
            timestamp=datetime.now().isoformat(),
            frame=frame,
            interpretation=interpretation,
            importance_score=importance,
            related_task=task_id,
            tags=tags or []
        )
        
        with self.lock:
            self.memory.append(entry)
            
            # Index by tags
            for tag in entry.tags:
                if tag not in self.indexed_memory:
                    self.indexed_memory[tag] = []
                self.indexed_memory[tag].append(entry)
        
        return entry
    
    def recall(self, query: str, limit: int = 5) -> List[VisualMemoryEntry]:
        """
        Recall visual memories based on query
        
        Args:
            query: Search query
            limit: Maximum results
        
        Returns:
            Matching visual memories
        """
        with self.lock:
            results = []
            
            # Search by tags
            if query in self.indexed_memory:
                results.extend(self.indexed_memory[query])
            
            # Search by interpretation
            for entry in self.memory:
                if query.lower() in entry.interpretation.lower():
                    if entry not in results:
                        results.append(entry)
            
            return results[:limit]
    
    def get_context(self, max_age_seconds: int = 300) -> str:
        """
        Get recent context from memory
        
        Args:
            max_age_seconds: Maximum age of memories to include
        
        Returns:
            String summary of recent visual context
        """
        cutoff_time = datetime.now() - timedelta(seconds=max_age_seconds)
        
        with self.lock:
            recent = [
                e for e in self.memory
                if datetime.fromisoformat(e.timestamp) > cutoff_time
            ]
        
        if not recent:
            return "No recent visual memories"
        
        # Build context string
        context_parts = [
            f"Recent visual observations ({len(recent)} entries):"
        ]
        
        for entry in recent[-5:]:  # Last 5 entries
            context_parts.append(
                f"- [{entry.timestamp}] {entry.interpretation}"
            )
        
        return "\n".join(context_parts)
    
    def clear_old_entries(self) -> int:
        """
        Remove entries older than retention period
        
        Returns:
            Number of entries removed
        """
        cutoff_time = datetime.now() - timedelta(days=self.retention_days)
        
        with self.lock:
            initial_count = len(self.memory)
            
            self.memory = deque(
                (e for e in self.memory
                 if datetime.fromisoformat(e.timestamp) > cutoff_time),
                maxlen=self.memory.maxlen
            )
            
            return initial_count - len(self.memory)


# ═══════════════════════════════════════════════════════════════════════════
# SCREEN TASK EXECUTION
# ═══════════════════════════════════════════════════════════════════════════

class ScreenTaskExecutor:
    """
    Executes tasks based on visual understanding.
    Clicks buttons, types text, navigates UI based on what JARVIS sees.
    """
    
    def __init__(self, vision_memory: VisualMemory):
        self.vision_memory = vision_memory
        self.execution_history: deque = deque(maxlen=500)
        self.lock = threading.Lock()
    
    def find_element(self, description: str, frame: ScreenFrame) -> Optional[ScreenElement]:
        """
        Find UI element matching description
        
        Args:
            description: What JARVIS is looking for
            frame: Current screen frame
        
        Returns:
            Matching element or None
        """
        description_lower = description.lower()
        
        for element in frame.elements:
            # Match by label
            if description_lower in element.label.lower():
                return element
            
            # Match by description
            if description_lower in element.description.lower():
                return element
        
        return None
    
    def click_element(self, element: ScreenElement) -> bool:
        """
        Click a UI element
        
        Args:
            element: Element to click
        
        Returns:
            Success status
        """
        try:
            import pyautogui
            
            # Get center of element
            loc = element.location
            x = loc.get('x', 0) + loc.get('width', 0) / 2
            y = loc.get('y', 0) + loc.get('height', 0) / 2
            
            # Click with human-like movement
            pyautogui.moveTo(x, y, duration=0.5)
            pyautogui.click()
            
            logger.info(f"Clicked element: {element.label}")
            return True
        
        except Exception as e:
            logger.error(f"Click failed: {e}")
            return False
    
    def type_text(self, text: str, clear_first: bool = False) -> bool:
        """
        Type text in focused input field
        
        Args:
            text: Text to type
            clear_first: Clear field before typing
        
        Returns:
            Success status
        """
        try:
            import pyautogui
            
            if clear_first:
                pyautogui.hotkey('cmd', 'a')  # macOS
                time.sleep(0.1)
            
            pyautogui.typestr(text, interval=0.05)
            logger.info(f"Typed: {text}")
            return True
        
        except Exception as e:
            logger.error(f"Type failed: {e}")
            return False
    
    def execute_task(
        self,
        task: str,
        frame: ScreenFrame,
        max_steps: int = 10
    ) -> Dict[str, Any]:
        """
        Execute a task based on visual understanding
        
        Args:
            task: What JARVIS should do
            frame: Current screen frame
            max_steps: Maximum action steps
        
        Returns:
            Execution result
        """
        execution_id = f"exec_{uuid.uuid4().hex[:8]}"
        steps = []
        
        try:
            # Parse task (simplified)
            task_lower = task.lower()
            
            # Find relevant elements
            if "click" in task_lower:
                # Extract what to click
                element_desc = task.split("click")[-1].strip()
                element = self.find_element(element_desc, frame)
                
                if element and element.is_clickable:
                    self.click_element(element)
                    steps.append(f"Clicked: {element.label}")
                else:
                    steps.append(f"Could not find clickable element: {element_desc}")
            
            elif "type" in task_lower:
                # Extract what to type
                text_to_type = task.split("type")[-1].strip()
                self.type_text(text_to_type)
                steps.append(f"Typed: {text_to_type}")
            
            # Record execution
            with self.lock:
                self.execution_history.append({
                    "execution_id": execution_id,
                    "task": task,
                    "timestamp": datetime.now().isoformat(),
                    "steps": steps,
                    "success": len(steps) > 0
                })
            
            return {
                "success": len(steps) > 0,
                "execution_id": execution_id,
                "steps": steps,
                "task": task
            }
        
        except Exception as e:
            logger.error(f"Task execution failed: {e}")
            return {
                "success": False,
                "execution_id": execution_id,
                "error": str(e),
                "task": task
            }


# ═══════════════════════════════════════════════════════════════════════════
# CONTINUOUS VISION MODE CONTROLLER
# ═══════════════════════════════════════════════════════════════════════════

class ContinuousVisionMode:
    """
    Manages JARVIS's continuous vision mode.
    Continuously monitors screen, maintains memory, executes tasks.
    """
    
    def __init__(self, brain_ref=None):
        self.brain = brain_ref
        self.mode = VisionMode.BLIND
        self.capture_engine = ScreenCaptureEngine(capture_interval=2.0)
        self.vision_memory = VisualMemory()
        self.task_executor = ScreenTaskExecutor(self.vision_memory)
        
        self.is_monitoring = False
        self.monitor_thread = None
        self.pending_tasks: deque = deque()
        self.lock = threading.Lock()
        
        logger.info("🎥 Continuous Vision Mode initialized")
    
    def activate_vision(self, mode: VisionMode = VisionMode.CONTINUOUS) -> Dict[str, Any]:
        """
        Activate vision mode
        
        Args:
            mode: Vision mode to activate
        
        Returns:
            Activation status
        """
        with self.lock:
            if self.is_monitoring:
                return {"success": False, "error": "Vision already active"}
            
            self.mode = mode
            self.is_monitoring = True
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(
            target=self._monitor_screen,
            daemon=True,
            name="JarvisVisionMonitor"
        )
        self.monitor_thread.start()
        
        logger.info(f"👁️  Vision mode activated: {mode.value}")
        
        return {
            "success": True,
            "mode": mode.value,
            "message": f"JARVIS is now watching the screen in {mode.value} mode"
        }
    
    def deactivate_vision(self) -> Dict[str, Any]:
        """
        Deactivate vision mode (go blind)
        
        Returns:
            Deactivation status
        """
        with self.lock:
            if not self.is_monitoring:
                return {"success": False, "error": "Vision not active"}
            
            self.is_monitoring = False
            self.mode = VisionMode.BLIND
        
        # Wait for monitoring thread to stop
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5.0)
        
        logger.info("🚫 Vision mode deactivated - Going blind")
        
        return {
            "success": True,
            "mode": "blind",
            "message": "JARVIS vision disabled"
        }
    
    def _monitor_screen(self) -> None:
        """Monitor screen continuously"""
        while self.is_monitoring:
            try:
                # Capture screen
                frame = self.capture_engine.capture_screen()
                
                # Analyze
                interpretation = self._analyze_frame(frame)
                
                # Remember
                self.vision_memory.remember(
                    frame=frame,
                    interpretation=interpretation,
                    importance=self._calculate_importance(frame),
                    tags=self._extract_tags(frame)
                )
                
                # Execute pending tasks
                if self.mode in (VisionMode.ACTIVE, VisionMode.CONTINUOUS):
                    self._execute_pending_tasks(frame)
                
                # Sleep before next capture
                time.sleep(self.capture_engine.capture_interval)
            
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(1.0)
    
    def _analyze_frame(self, frame: ScreenFrame) -> str:
        """Analyze frame and return interpretation"""
        parts = []
        
        if frame.text_content:
            parts.append(f"Text: {frame.text_content[:100]}...")
        
        if frame.detected_changes:
            parts.append(f"Changes: {', '.join(frame.detected_changes)}")
        
        if frame.elements:
            parts.append(f"Elements: {', '.join(e.label for e in frame.elements[:5])}")
        
        return " | ".join(parts) if parts else "Screen monitored"
    
    def _calculate_importance(self, frame: ScreenFrame) -> float:
        """Calculate importance score for frame"""
        score = 0.5
        
        # Important if changes detected
        if frame.detected_changes:
            score += 0.3
        
        # Important if notifications
        for element in frame.elements:
            if element.element_type == ElementType.NOTIFICATION:
                score += 0.2
        
        return min(1.0, score)
    
    def _extract_tags(self, frame: ScreenFrame) -> List[str]:
        """Extract tags from frame"""
        tags = []
        
        # Tag by element types
        for element in frame.elements:
            tags.append(element.element_type.value)
        
        # Tag by detected changes
        for change in frame.detected_changes:
            if "new" in change.lower():
                tags.append("new_content")
            if "removed" in change.lower():
                tags.append("removed_content")
        
        return list(set(tags))  # Remove duplicates
    
    def _execute_pending_tasks(self, frame: ScreenFrame) -> None:
        """Execute tasks pending from queue"""
        while True:
            with self.lock:
                if not self.pending_tasks:
                    break
                
                task = self.pending_tasks.popleft()
            
            # Execute task
            result = self.task_executor.execute_task(task, frame)
            logger.info(f"Task executed: {result}")
    
    def queue_task(self, task_description: str) -> Dict[str, Any]:
        """
        Queue a task to execute when vision is active
        
        Args:
            task_description: What JARVIS should do
        
        Returns:
            Queue status
        """
        if not self.is_monitoring:
            return {
                "success": False,
                "error": "Vision not active. Activate with 'go vision' command"
            }
        
        with self.lock:
            self.pending_tasks.append(task_description)
        
        return {
            "success": True,
            "task": task_description,
            "queue_size": len(self.pending_tasks),
            "message": f"Task queued: {task_description}"
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get current vision status"""
        return {
            "mode": self.mode.value,
            "is_monitoring": self.is_monitoring,
            "memory_entries": len(self.vision_memory.memory),
            "pending_tasks": len(self.pending_tasks),
            "recent_context": self.vision_memory.get_context(),
            "timestamp": datetime.now().isoformat()
        }
    
    def remember_context(self) -> str:
        """Get visual context for AI processing"""
        return self.vision_memory.get_context()


if __name__ == "__main__":
    print("🎥 JARVIS Vision Memory System")
    print("Enables continuous screen monitoring and visual memory")
