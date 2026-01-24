import hashlib
from datetime import datetime

class FraudEngine:
    def __init__(self):
        self.device_registry = {}
        self.ip_registry = {}
    
    def check_fraud_patterns(self, request_data: dict) -> dict:
        flags = []
        risk_level = "LOW"
        
        device_fp = request_data.get("device_fingerprint")
        ip_address = request_data.get("ip_address")
        customer_id = request_data.get("customer_id")
        
        if device_fp:
            device_check = self._check_device(device_fp, customer_id)
            if device_check["suspicious"]:
                flags.extend(device_check["flags"])
                risk_level = "HIGH"
        
        if ip_address:
            ip_check = self._check_ip(ip_address, customer_id)
            if ip_check["suspicious"]:
                flags.extend(ip_check["flags"])
                risk_level = "MEDIUM" if risk_level == "LOW" else "HIGH"
        
        geo_check = self._check_geo_location(request_data.get("geo_data", {}))
        if geo_check["suspicious"]:
            flags.extend(geo_check["flags"])
        
        return {
            "fraud_risk": risk_level,
            "flags": flags,
            "device_fingerprint": device_fp,
            "ip_address": ip_address
        }
    
    def _check_device(self, device_fp: str, customer_id: str) -> dict:
        if device_fp not in self.device_registry:
            self.device_registry[device_fp] = {"customers": [customer_id], "count": 1, "first_seen": datetime.now()}
            return {"suspicious": False, "flags": []}
        
        device_info = self.device_registry[device_fp]
        device_info["count"] += 1
        
        if customer_id not in device_info["customers"]:
            device_info["customers"].append(customer_id)
        
        if len(device_info["customers"]) > 5:
            return {"suspicious": True, "flags": ["DEVICE_SHARED_MULTIPLE_CUSTOMERS"]}
        
        if device_info["count"] > 10 and (datetime.now() - device_info["first_seen"]).days < 1:
            return {"suspicious": True, "flags": ["DEVICE_HIGH_FREQUENCY"]}
        
        return {"suspicious": False, "flags": []}
    
    def _check_ip(self, ip_address: str, customer_id: str) -> dict:
        if ip_address not in self.ip_registry:
            self.ip_registry[ip_address] = {"customers": [customer_id], "count": 1}
            return {"suspicious": False, "flags": []}
        
        ip_info = self.ip_registry[ip_address]
        ip_info["count"] += 1
        
        if customer_id not in ip_info["customers"]:
            ip_info["customers"].append(customer_id)
        
        if len(ip_info["customers"]) > 10:
            return {"suspicious": True, "flags": ["IP_SHARED_MULTIPLE_CUSTOMERS"]}
        
        return {"suspicious": False, "flags": []}
    
    def _check_geo_location(self, geo_data: dict) -> dict:
        country = geo_data.get("country", "IN")
        
        if country != "IN":
            return {"suspicious": True, "flags": ["NON_INDIA_LOCATION"]}
        
        return {"suspicious": False, "flags": []}
    
    def generate_device_fingerprint(self, user_agent: str, ip: str, headers: dict) -> str:
        fp_string = f"{user_agent}|{ip}|{headers.get('Accept-Language', '')}|{headers.get('Accept-Encoding', '')}"
        return hashlib.sha256(fp_string.encode()).hexdigest()[:16]
