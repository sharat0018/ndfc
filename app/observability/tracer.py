import time
from datetime import datetime
from typing import Optional, Dict
from contextlib import contextmanager

class DistributedTracer:
    def __init__(self):
        self.traces: Dict[str, list] = {}
    
    @contextmanager
    def trace_span(self, correlation_id: str, span_name: str, tags: dict = None):
        start_time = time.time()
        span_data = {
            "span_name": span_name,
            "start_time": datetime.now().isoformat(),
            "tags": tags or {}
        }
        
        try:
            yield span_data
            span_data["status"] = "success"
        except Exception as e:
            span_data["status"] = "error"
            span_data["error"] = str(e)
            raise
        finally:
            span_data["duration_ms"] = (time.time() - start_time) * 1000
            span_data["end_time"] = datetime.now().isoformat()
            
            if correlation_id not in self.traces:
                self.traces[correlation_id] = []
            self.traces[correlation_id].append(span_data)
    
    def get_trace(self, correlation_id: str) -> list:
        return self.traces.get(correlation_id, [])
    
    def export_trace(self, correlation_id: str) -> dict:
        spans = self.get_trace(correlation_id)
        if not spans:
            return {}
        
        total_duration = sum(s.get("duration_ms", 0) for s in spans)
        
        return {
            "correlation_id": correlation_id,
            "total_duration_ms": total_duration,
            "span_count": len(spans),
            "spans": spans
        }

tracer = DistributedTracer()
