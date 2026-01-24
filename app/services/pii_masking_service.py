def mask_pan(pan: str) -> str:
    if not pan or len(pan) < 10:
        return pan
    return pan[:5] + "XXXX" + pan[-1]

def mask_aadhaar(aadhaar: str) -> str:
    clean = aadhaar.replace(" ", "").replace("-", "")
    if len(clean) < 12:
        return aadhaar
    return "XXXX-XXXX-" + clean[-4:]

def mask_phone(phone: str) -> str:
    clean = phone.replace(" ", "").replace("-", "").replace("+", "")
    if len(clean) < 10:
        return phone
    return "XXXXXX" + clean[-4:]

def mask_pii_in_dict(data: dict) -> dict:
    masked = {}
    for key, value in data.items():
        if isinstance(value, dict):
            masked[key] = mask_pii_in_dict(value)
        elif isinstance(value, list):
            masked[key] = [mask_pii_in_dict(item) if isinstance(item, dict) else item for item in value]
        elif key.lower() in ["pan", "pan_number"]:
            masked[key] = mask_pan(str(value))
        elif key.lower() in ["aadhaar", "aadhaar_number"]:
            masked[key] = mask_aadhaar(str(value))
        elif key.lower() in ["phone", "mobile", "phone_number", "mobile_number"]:
            masked[key] = mask_phone(str(value))
        else:
            masked[key] = value
    return masked
