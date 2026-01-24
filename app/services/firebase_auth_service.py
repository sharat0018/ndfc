"""
Firebase Authentication Service
Role-based access control for NBFC system
"""

from firebase_admin import auth
from typing import Dict, Optional
import json

class FirebaseAuthService:
    def __init__(self):
        self.roles = {
            'admin': ['read', 'write', 'delete', 'manage_users'],
            'agent': ['read', 'write', 'customer_interaction'],
            'underwriter': ['read', 'write', 'risk_assessment'],
            'verification_officer': ['read', 'write', 'document_verification'],
            'payment_system': ['read', 'write', 'payment_processing'],
            'analytics': ['read', 'analytics_dashboard'],
            'customer': ['read_own_data']
        }
    
    def create_user_with_role(self, email: str, password: str, role: str, user_data: Dict) -> str:
        """Create user with custom claims for role-based access"""
        try:
            # Create user
            user = auth.create_user(
                email=email,
                password=password,
                display_name=user_data.get('name', ''),
                phone_number=user_data.get('phone', None)
            )
            
            # Set custom claims for role
            custom_claims = {
                'role': role,
                'permissions': self.roles.get(role, []),
                'created_at': user_data.get('created_at'),
                'employee_id': user_data.get('employee_id')
            }
            
            auth.set_custom_user_claims(user.uid, custom_claims)
            
            return user.uid
            
        except Exception as e:
            print(f"Error creating user: {e}")
            return None
    
    def update_user_role(self, uid: str, new_role: str) -> bool:
        """Update user role and permissions"""
        try:
            custom_claims = {
                'role': new_role,
                'permissions': self.roles.get(new_role, [])
            }
            
            auth.set_custom_user_claims(uid, custom_claims)
            return True
            
        except Exception as e:
            print(f"Error updating user role: {e}")
            return False
    
    def verify_user_permission(self, uid: str, required_permission: str) -> bool:
        """Verify if user has required permission"""
        try:
            user = auth.get_user(uid)
            custom_claims = user.custom_claims or {}
            
            user_permissions = custom_claims.get('permissions', [])
            return required_permission in user_permissions
            
        except Exception as e:
            print(f"Error verifying permission: {e}")
            return False
    
    def get_user_role(self, uid: str) -> Optional[str]:
        """Get user role"""
        try:
            user = auth.get_user(uid)
            custom_claims = user.custom_claims or {}
            return custom_claims.get('role')
            
        except Exception as e:
            print(f"Error getting user role: {e}")
            return None
    
    def create_system_users(self):
        """Create default system users"""
        system_users = [
            {
                'email': 'admin@nbfc.com',
                'password': 'Admin@123',
                'role': 'admin',
                'data': {'name': 'System Admin', 'employee_id': 'EMP001'}
            },
            {
                'email': 'agent@nbfc.com',
                'password': 'Agent@123',
                'role': 'agent',
                'data': {'name': 'Loan Agent', 'employee_id': 'EMP002'}
            },
            {
                'email': 'underwriter@nbfc.com',
                'password': 'Under@123',
                'role': 'underwriter',
                'data': {'name': 'Risk Underwriter', 'employee_id': 'EMP003'}
            }
        ]
        
        for user_info in system_users:
            uid = self.create_user_with_role(
                user_info['email'],
                user_info['password'],
                user_info['role'],
                user_info['data']
            )
            if uid:
                print(f"Created user: {user_info['email']} with role: {user_info['role']}")

# Global auth service
firebase_auth = FirebaseAuthService()