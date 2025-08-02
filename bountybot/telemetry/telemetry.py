"""Telemetry collection and reporting."""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class Telemetry:
    """Collects and reports tool usage and performance metrics."""
    
    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize telemetry collector.
        
        Args:
            output_dir: Directory to save telemetry data
        """
        self.output_dir = Path(output_dir or "data/telemetry")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_session = {
            "start_time": datetime.now().isoformat(),
            "events": [],
            "metrics": {}
        }
    
    def log_event(self, event_type: str, data: Dict):
        """Log a telemetry event.
        
        Args:
            event_type: Type of event
            data: Event data
        """
        event = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        
        self.current_session["events"].append(event)
        self._save_session()
        
        logger.debug(f"Telemetry event: {event_type}")
    
    def update_metrics(self, metrics: Dict):
        """Update session metrics.
        
        Args:
            metrics: Metrics to update
        """
        self.current_session["metrics"].update(metrics)
        self._save_session()
        
        logger.debug("Updated telemetry metrics")
    
    def end_session(self):
        """End the current telemetry session."""
        self.current_session["end_time"] = datetime.now().isoformat()
        self._save_session()
        
        logger.info("Ended telemetry session")
    
    def _save_session(self):
        """Save current session data."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_file = self.output_dir / f"session_{timestamp}.json"
        
        with open(session_file, "w") as f:
            json.dump(self.current_session, f, indent=4)
    
    def get_metrics(self) -> Dict:
        """Get current session metrics.
        
        Returns:
            Session metrics
        """
        return self.current_session["metrics"]
    
    def get_events(self, event_type: Optional[str] = None) -> List[Dict]:
        """Get session events.
        
        Args:
            event_type: Optional event type to filter by
            
        Returns:
            List of events
        """
        events = self.current_session["events"]
        if event_type:
            events = [e for e in events if e["type"] == event_type]
        return events

# Global telemetry instance
telemetry = Telemetry() 