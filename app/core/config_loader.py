import json
import os
from pathlib import Path
from typing import Any, Dict

class ConfigLoader:
    def __init__(self, config_dir: str = None):
        self.env = os.getenv("APP_ENV", "dev")
        
        if config_dir:
            self.config_dir = Path(config_dir)
        else:
            self.config_dir = Path(__file__).parent.parent / "config"
        
        self.configs: Dict[str, Any] = {}
    
    def load(self, config_name: str) -> dict:
        if config_name in self.configs:
            return self.configs[config_name]
        
        config_path = self.config_dir / f"{config_name}.json"
        
        if not config_path.exists():
            return {}
        
        with open(config_path) as f:
            self.configs[config_name] = json.load(f)
        
        return self.configs[config_name]
    
    def get(self, config_name: str, key: str, default: Any = None) -> Any:
        config = self.load(config_name)
        return config.get(key, default)
    
    def get_env(self) -> str:
        return self.env
