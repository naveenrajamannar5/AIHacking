"""Telemetry module for tracking usage metrics and generating reports."""
import json
import time
from datetime import datetime, date
from pathlib import Path
from threading import Lock
from typing import Dict, List, Optional, Union

class Telemetry:
    """Singleton class for tracking metrics."""
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize telemetry storage."""
        self.data_dir = Path(__file__).resolve().parent.parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.metrics_file = self.data_dir / "metrics.json"
        self.daily_file = self.data_dir / f"metrics_{date.today()}.json"
        
        # Initialize or load metrics
        self.metrics = self._load_metrics()
        self.daily_metrics = self._load_daily_metrics()
        
        # Track active operations
        self.active_operations: Dict[str, float] = {}
    
    def _load_metrics(self) -> Dict:
        """Load or initialize all-time metrics."""
        if self.metrics_file.exists():
            with open(self.metrics_file, "r") as f:
                return json.load(f)
        return {
            "http_requests": 0,
            "openai_tokens": 0,
            "openai_cost": 0.0,
            "scans_completed": 0,
            "vulnerabilities_found": 0,
            "errors": 0,
            "operation_times": {},
            "vulnerability_types": {}
        }
    
    def _load_daily_metrics(self) -> Dict:
        """Load or initialize daily metrics."""
        if self.daily_file.exists():
            with open(self.daily_file, "r") as f:
                return json.load(f)
        return {
            "date": str(date.today()),
            "http_requests": 0,
            "openai_tokens": 0,
            "openai_cost": 0.0,
            "scans_completed": 0,
            "vulnerabilities_found": 0,
            "errors": 0,
            "operation_times": {},
            "vulnerability_types": {},
            "hourly_activity": {str(i): 0 for i in range(24)}
        }
    
    def _save_metrics(self):
        """Save metrics to disk."""
        with open(self.metrics_file, "w") as f:
            json.dump(self.metrics, f, indent=2)
        with open(self.daily_file, "w") as f:
            json.dump(self.daily_metrics, f, indent=2)
    
    def increment(self, metric: str, value: Union[int, float] = 1):
        """Increment a metric counter.
        
        Args:
            metric: Name of the metric to increment
            value: Value to increment by (default: 1)
        """
        with self._lock:
            # Update all-time metrics
            if metric in self.metrics:
                self.metrics[metric] += value
            else:
                self.metrics[metric] = value
            
            # Update daily metrics
            if metric in self.daily_metrics:
                self.daily_metrics[metric] += value
            else:
                self.daily_metrics[metric] = value
            
            # Update hourly activity
            hour = str(datetime.now().hour)
            self.daily_metrics["hourly_activity"][hour] += 1
            
            self._save_metrics()
    
    def start_operation(self, name: str):
        """Start timing an operation.
        
        Args:
            name: Name of the operation
        """
        self.active_operations[name] = time.time()
    
    def end_operation(self, name: str):
        """End timing an operation and record its duration.
        
        Args:
            name: Name of the operation
        """
        if name in self.active_operations:
            duration = time.time() - self.active_operations.pop(name)
            
            # Update operation times in both metric sets
            for metrics in [self.metrics, self.daily_metrics]:
                if "operation_times" not in metrics:
                    metrics["operation_times"] = {}
                if name not in metrics["operation_times"]:
                    metrics["operation_times"][name] = []
                metrics["operation_times"][name].append(duration)
            
            self._save_metrics()
    
    def record_vulnerability(self, vuln_type: str):
        """Record a found vulnerability.
        
        Args:
            vuln_type: Type of vulnerability (e.g., 'XSS', 'SQLi')
        """
        self.increment("vulnerabilities_found")
        
        # Update vulnerability type counts in both metric sets
        for metrics in [self.metrics, self.daily_metrics]:
            if "vulnerability_types" not in metrics:
                metrics["vulnerability_types"] = {}
            if vuln_type not in metrics["vulnerability_types"]:
                metrics["vulnerability_types"][vuln_type] = 0
            metrics["vulnerability_types"][vuln_type] += 1
        
        self._save_metrics()
    
    def record_openai_usage(self, tokens: int, cost: float):
        """Record OpenAI API usage.
        
        Args:
            tokens: Number of tokens used
            cost: Cost in USD
        """
        self.increment("openai_tokens", tokens)
        self.increment("openai_cost", cost)
    
    def get_daily_summary(self) -> Dict:
        """Get a summary of today's metrics.
        
        Returns:
            Dict containing daily metrics summary
        """
        return {
            "date": self.daily_metrics["date"],
            "scans_completed": self.daily_metrics["scans_completed"],
            "vulnerabilities": {
                "total": self.daily_metrics["vulnerabilities_found"],
                "by_type": self.daily_metrics["vulnerability_types"]
            },
            "costs": {
                "openai_tokens": self.daily_metrics["openai_tokens"],
                "openai_cost": f"${self.daily_metrics['openai_cost']:.2f}"
            },
            "performance": {
                "http_requests": self.daily_metrics["http_requests"],
                "errors": self.daily_metrics["errors"],
                "error_rate": (
                    self.daily_metrics["errors"] / self.daily_metrics["http_requests"]
                    if self.daily_metrics["http_requests"] > 0 else 0
                )
            },
            "activity": self.daily_metrics["hourly_activity"]
        }
    
    def get_all_time_summary(self) -> Dict:
        """Get a summary of all-time metrics.
        
        Returns:
            Dict containing all-time metrics summary
        """
        return {
            "total_scans": self.metrics["scans_completed"],
            "total_vulnerabilities": {
                "count": self.metrics["vulnerabilities_found"],
                "by_type": self.metrics["vulnerability_types"]
            },
            "total_costs": {
                "openai_tokens": self.metrics["openai_tokens"],
                "openai_cost": f"${self.metrics['openai_cost']:.2f}"
            },
            "reliability": {
                "http_requests": self.metrics["http_requests"],
                "errors": self.metrics["errors"],
                "error_rate": (
                    self.metrics["errors"] / self.metrics["http_requests"]
                    if self.metrics["http_requests"] > 0 else 0
                )
            }
        }

# Global telemetry instance
telemetry = Telemetry() 