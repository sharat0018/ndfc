import pytest
from app.services.pii_masking_service import mask_pan, mask_aadhaar, mask_phone, mask_pii_in_dict

def test_mask_pan():
    assert mask_pan("ABCDE1234F") == "ABCDEXXXXF"
    assert mask_pan("XYZAB5678C") == "XYZABXXXXC"

def test_mask_aadhaar():
    assert mask_aadhaar("1234 5678 9012") == "XXXX-XXXX-9012"
    assert mask_aadhaar("123456789012") == "XXXX-XXXX-9012"

def test_mask_phone():
    assert mask_phone("9876543210") == "XXXXXX3210"
    assert mask_phone("+91 9876543210") == "XXXXXX3210"

def test_mask_pii_in_dict():
    data = {
        "pan": "ABCDE1234F",
        "aadhaar": "1234 5678 9012",
        "phone": "9876543210",
        "name": "Test User"
    }
    
    masked = mask_pii_in_dict(data)
    
    assert masked["pan"] == "ABCDEXXXXF"
    assert masked["aadhaar"] == "XXXX-XXXX-9012"
    assert masked["phone"] == "XXXXXX3210"
    assert masked["name"] == "Test User"

def test_mask_nested_dict():
    data = {
        "customer": {
            "pan_number": "ABCDE1234F",
            "mobile_number": "9876543210"
        }
    }
    
    masked = mask_pii_in_dict(data)
    
    assert masked["customer"]["pan_number"] == "ABCDEXXXXF"
    assert masked["customer"]["mobile_number"] == "XXXXXX3210"
