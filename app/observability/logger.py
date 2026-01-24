import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

class MultiLevelLogger:
    def __init__(self, name: str = "nbfc-system"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        Path("logs").mkdir(exist_ok=True)
        
        error_handler = logging.FileHandler("logs/error.log")
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(self._get_formatter())
        
        warn_handler = logging.FileHandler("logs/warn.log")
        warn_handler.setLevel(logging.WARNING)
        warn_handler.setFormatter(self._get_formatter())
        
        info_handler = logging.FileHandler("logs/info.log")
        info_handler.setLevel(logging.INFO)
        info_handler.setFormatter(self._get_formatter())
        
        audit_handler = logging.FileHandler("logs/audit.log")
        audit_handler.setLevel(logging.INFO)
        audit_handler.setFormatter(self._get_formatter())
        
        self.logger.addHandler(error_handler)
        self.logger.addHandler(warn_handler)
        self.logger.addHandler(info_handler)
        
        self.audit_logger = logging.getLogger(f"{name}.audit")
        self.audit_logger.addHandler(audit_handler)
    
    def _get_formatter(self):
        return logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    def error(self, message: str, correlation_id: Optional[str] = None, **kwargs):
        log_data = {"message": message, "correlation_id": correlation_id, **kwargs}
        self.logger.error(json.dumps(log_data))
    
    def warn(self, message: str, correlation_id: Optional[str] = None, **kwargs):
        log_data = {"message": message, "correlation_id": correlation_id, **kwargs}
        self.logger.warning(json.dumps(log_data))
    
    def info(self, message: str, correlation_id: Optional[str] = None, **kwargs):
        log_data = {"message": message, "correlation_id": correlation_id, **kwargs}
        self.logger.info(json.dumps(log_data))
    
    def audit(self, event_type: str, data: dict, correlation_id: Optional[str] = None):
        audit_data = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "correlation_id": correlation_id,
            "data": data
        }
        self.audit_logger.info(json.dumps(audit_data))

logger = MultiLevelLogger()
