from collections import defaultdict
from datetime import datetime
from typing import Dict

class MetricsCollector:
    def __init__(self):
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = {}
        self.histograms: Dict[str, list] = defaultdict(list)
        self.timers: Dict[str, list] = defaultdict(list)
    
    def increment_counter(self, name: str, value: int = 1, labels: dict = None):
        key = self._make_key(name, labels)
        self.counters[key] += value
    
    def set_gauge(self, name: str, value: float, labels: dict = None):
        key = self._make_key(name, labels)
        self.gauges[key] = value
    
    def observe_histogram(self, name: str, value: float, labels: dict = None):
        key = self._make_key(name, labels)
        self.histograms[key].append(value)
    
    def record_timer(self, name: str, duration_ms: float, labels: dict = None):
        key = self._make_key(name, labels)
        self.timers[key].append(duration_ms)
    
    def _make_key(self, name: str, labels: dict = None) -> str:
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def export_prometheus(self) -> str:
        lines = []
        
        for name, value in self.counters.items():
            lines.append(f"# TYPE {name} counter")
            lines.append(f"{name} {value}")
        
        for name, value in self.gauges.items():
            lines.append(f"# TYPE {name} gauge")
            lines.append(f"{name} {value}")
        
        for name, values in self.histograms.items():
            if values:
                lines.append(f"# TYPE {name} histogram")
                lines.append(f"{name}_sum {sum(values)}")
                lines.append(f"{name}_count {len(values)}")
        
        return "\n".join(lines)
    
    def get_metrics(self) -> dict:
        return {
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": {k: {"count": len(v), "sum": sum(v), "avg": sum(v)/len(v) if v else 0} for k, v in self.histograms.items()},
            "timers": {k: {"count": len(v), "avg_ms": sum(v)/len(v) if v else 0} for k, v in self.timers.items()}
        }

metrics = MetricsCollector()
