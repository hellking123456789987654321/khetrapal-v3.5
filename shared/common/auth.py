"""
Authentication and Authorization Framework

Implements:
- User authentication (OAuth2, JWT)
- Role-Based Access Control (RBAC)
- Attribute-Based Access Control (ABAC)
- API key authentication
- MFA support
"""

from typing import Optional, List, Dict, Any, Set
from datetime import datetime, timedelta
from enum import Enum
from pydantic import BaseModel, Field
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, APIKeyHeader
import pyotp
from shared.common.security import JWTManager, password_hasher, secure_random


# Security schemes
bearer_scheme = HTTPBearer()
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class Permission(str, Enum):
    """System permissions"""
    # Event permissions
    EVENT_READ = "event:read"
    EVENT_WRITE = "event:write"
    EVENT_DELETE = "event:delete"
    
    # Alert permissions
    ALERT_READ = "alert:read"
    ALERT_WRITE = "alert:write"
    ALERT_ASSIGN = "alert:assign"
    ALERT_CLOSE = "alert:close"
    
    # Incident permissions
    INCIDENT_READ = "incident:read"
    INCIDENT_WRITE = "incident:write"
    INCIDENT_MANAGE = "incident:manage"
    
    # Playbook permissions
    PLAYBOOK_READ = "playbook:read"
    PLAYBOOK_WRITE = "playbook:write"
    PLAYBOOK_EXECUTE = "playbook:execute"
    PLAYBOOK_APPROVE = "playbook:approve"
    
    # Threat Intel permissions
    THREAT_INTEL_READ = "threat_intel:read"
    THREAT_INTEL_WRITE = "threat_intel:write"
    
    # User management
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    USER_DELETE = "user:delete"
    
    # System administration
    SYSTEM_ADMIN = "system:admin"
    SYSTEM_CONFIG = "system:config"
    SYSTEM_AUDIT = "system:audit"
    
    # AI/ML permissions
    AI_QUERY = "ai:query"
    AI_TRAIN = "ai:train"
    AI_DEPLOY = "ai:deploy"


class Role(str, Enum):
    """Predefined system roles"""
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    SOC_MANAGER = "soc_manager"
    SOC_ANALYST = "soc_analyst"
    INCIDENT_RESPONDER = "incident_responder"
    THREAT_HUNTER = "threat_hunter"
    SECURITY_ENGINEER = "security_engineer"
    AUDITOR = "auditor"
    READ_ONLY = "read_only"


# Role to permissions mapping
ROLE_PERMISSIONS: Dict[Role, Set[Permission]] = {
    Role.SUPER_ADMIN: set(Permission),  # All permissions
    
    Role.ADMIN: {
        Permission.EVENT_READ, Permission.EVENT_WRITE,
        Permission.ALERT_READ, Permission.ALERT_WRITE, Permission.ALERT_ASSIGN, Permission.ALERT_CLOSE,
        Permission.INCIDENT_READ, Permission.INCIDENT_WRITE, Permission.INCIDENT_MANAGE,
        Permission.PLAYBOOK_READ, Permission.PLAYBOOK_WRITE, Permission.PLAYBOOK_EXECUTE,
        Permission.THREAT_INTEL_READ, Permission.THREAT_INTEL_WRITE,
        Permission.USER_READ, Permission.USER_WRITE,
        Permission.SYSTEM_CONFIG, Permission.SYSTEM_AUDIT,
        Permission.AI_QUERY,
    },
    
    Role.SOC_MANAGER: {
        Permission.EVENT_READ,
        Permission.ALERT_READ, Permission.ALERT_WRITE, Permission.ALERT_ASSIGN, Permission.ALERT_CLOSE,
        Permission.INCIDENT_READ, Permission.INCIDENT_WRITE, Permission.INCIDENT_MANAGE,
        Permission.PLAYBOOK_READ, Permission.PLAYBOOK_EXECUTE, Permission.PLAYBOOK_APPROVE,
        Permission.THREAT_INTEL_READ,
        Permission.USER_READ,
        Permission.SYSTEM_AUDIT,
        Permission.AI_QUERY,
    },
    
    Role.SOC_ANALYST: {
        Permission.EVENT_READ,
        Permission.ALERT_READ, Permission.ALERT_WRITE, Permission.ALERT_ASSIGN,
        Permission.INCIDENT_READ, Permission.INCIDENT_WRITE,
        Permission.PLAYBOOK_READ, Permission.PLAYBOOK_EXECUTE,
        Permission.THREAT_INTEL_READ,
        Permission.AI_QUERY,
    },
    
    Role.INCIDENT_RESPONDER: {
        Permission.EVENT_READ,
        Permission.ALERT_READ,
        Permission.INCIDENT_READ, Permission.INCIDENT_WRITE, Permission.INCIDENT_MANAGE,
        Permission.PLAYBOOK_READ, Permission.PLAYBOOK_EXECUTE,
        Permission.THREAT_INTEL_READ,
        Permission.AI_QUERY,
    },
    
    Role.THREAT_HUNTER: {
        Permission.EVENT_READ,
        Permission.ALERT_READ,
        Permission.INCIDENT_READ,
        Permission.PLAYBOOK_READ,
        Permission.THREAT_INTEL_READ, Permission.THREAT_INTEL_WRITE,
        Permission.AI_QUERY,
    },
    
    Role.SECURITY_ENGINEER: {
        Permission.EVENT_READ,
        Permission.ALERT_READ,
        Permission.PLAYBOOK_READ, Permission.PLAYBOOK_WRITE,
        Permission.THREAT_INTEL_READ,
        Permission.SYSTEM_CONFIG,
        Permission.AI_QUERY, Permission.AI_TRAIN, Permission.AI_DEPLOY,
    },
    
    Role.AUDITOR: {
        Permission.EVENT_READ,
        Permission.ALERT_READ,
        Permission.INCIDENT_READ,
        Permission.PLAYBOOK_READ,
        Permission.THREAT_INTEL_READ,
        Permission.USER_READ,
        Permission.SYSTEM_AUDIT,
    },
    
    Role.READ_ONLY: {
        Permission.EVENT_READ,
        Permission.ALERT_READ,
        Permission.INCIDENT_READ,
        Permission.THREAT_INTEL_READ,
    },
}


class User(BaseModel):
    """User model"""
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    roles: List[Role] = Field(default_factory=list)
    permissions: Set[Permission] = Field(default_factory=set)
    is_active: bool = True
    is_superuser: bool = False
    mfa_enabled: bool = False
    mfa_secret: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has specific permission"""
        if self.is_superuser:
            return True
        
        # Check explicit permissions
        if permission in self.permissions:
            return True
        
        # Check role-based permissions
        for role in self.roles:
            if permission in ROLE_PERMISSIONS.get(role, set()):
                return True
        
        return False
    
    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """Check if user has any of the specified permissions"""
        return any(self.has_permission(perm) for perm in permissions)
    
    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """Check if user has all of the specified permissions"""
        return all(self.has_permission(perm) for perm in permissions)
    
    def has_role(self, role: Role) -> bool:
        """Check if user has specific role"""
        return role in self.roles
    
    def get_all_permissions(self) -> Set[Permission]:
        """Get all permissions (explicit + role-based)"""
        if self.is_superuser:
            return set(Permission)
        
        all_perms = set(self.permissions)
        for role in self.roles:
            all_perms.update(ROLE_PERMISSIONS.get(role, set()))
        
        return all_perms


class TokenData(BaseModel):
    """JWT token data"""
    user_id: str
    username: str
    roles: List[Role]
    permissions: List[Permission]
    token_type: str  # access or refresh


class MFAManager:
    """Multi-Factor Authentication manager"""
    
    @staticmethod
    def generate_secret() -> str:
        """Generate MFA secret"""
        return pyotp.random_base32()
    
    @staticmethod
    def get_totp_uri(secret: str, username: str, issuer: str = "SuperSOC") -> str:
        """Get TOTP URI for QR code generation"""
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(name=username, issuer_name=issuer)
    
    @staticmethod
    def verify_totp(secret: str, token: str) -> bool:
        """Verify TOTP token"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token, valid_window=1)


class AuthenticationService:
    """Authentication service"""
    
    def __init__(self, jwt_manager: JWTManager):
        self.jwt_manager = jwt_manager
        self.mfa_manager = MFAManager()
    
    def authenticate_user(
        self,
        username: str,
        password: str,
        user_db: Dict[str, Dict[str, Any]]  # In production, use actual database
    ) -> Optional[User]:
        """Authenticate user with username and password"""
        user_data = user_db.get(username)
        if not user_data:
            return None
        
        if not password_hasher.verify(password, user_data['password_hash']):
            return None
        
        return User(**user_data)
    
    def create_tokens(self, user: User) -> Dict[str, str]:
        """Create access and refresh tokens"""
        access_token = self.jwt_manager.create_access_token(
            subject=user.id,
            additional_claims={
                "username": user.username,
                "roles": [role.value for role in user.roles],
                "permissions": [perm.value for perm in user.get_all_permissions()]
            }
        )
        
        refresh_token = self.jwt_manager.create_refresh_token(subject=user.id)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    def verify_mfa(self, user: User, token: str) -> bool:
        """Verify MFA token"""
        if not user.mfa_enabled or not user.mfa_secret:
            return True
        
        return self.mfa_manager.verify_totp(user.mfa_secret, token)


class AuthorizationService:
    """Authorization service implementing RBAC and ABAC"""
    
    @staticmethod
    def check_permission(user: User, required_permission: Permission) -> bool:
        """Check if user has required permission"""
        return user.has_permission(required_permission)
    
    @staticmethod
    def check_any_permission(user: User, required_permissions: List[Permission]) -> bool:
        """Check if user has any of the required permissions"""
        return user.has_any_permission(required_permissions)
    
    @staticmethod
    def check_all_permissions(user: User, required_permissions: List[Permission]) -> bool:
        """Check if user has all required permissions"""
        return user.has_all_permissions(required_permissions)
    
    @staticmethod
    def check_role(user: User, required_role: Role) -> bool:
        """Check if user has required role"""
        return user.has_role(required_role)
    
    @staticmethod
    def evaluate_policy(
        user: User,
        resource: str,
        action: str,
        context: Dict[str, Any]
    ) -> bool:
        """
        Evaluate ABAC policy
        
        Example context:
        {
            "ip_address": "192.168.1.1",
            "time": datetime.now(),
            "resource_owner": "user123",
            "sensitivity_level": "high"
        }
        """
        # Basic ABAC rules (extend based on requirements)
        
        # Rule 1: Superusers can do anything
        if user.is_superuser:
            return True
        
        # Rule 2: Users can only access their own resources (unless admin)
        if context.get("resource_owner") and context["resource_owner"] != user.id:
            if not user.has_role(Role.ADMIN):
                return False
        
        # Rule 3: High sensitivity resources require specific permissions
        if context.get("sensitivity_level") == "high":
            if not user.has_permission(Permission.SYSTEM_ADMIN):
                return False
        
        # Rule 4: Time-based access control (business hours only)
        if context.get("require_business_hours", False):
            current_time = context.get("time", datetime.utcnow())
            if current_time.weekday() >= 5 or not (9 <= current_time.hour < 17):
                return False
        
        return True


# Dependency functions for FastAPI

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    jwt_manager: JWTManager = None  # Inject from app state
) -> User:
    """Get current authenticated user from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt_manager.verify_token(token)
        
        # In production, fetch user from database
        user = User(
            id=payload["sub"],
            username=payload.get("username", ""),
            email="",
            roles=[Role(r) for r in payload.get("roles", [])],
            permissions={Permission(p) for p in payload.get("permissions", [])}
        )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )
        
        return user
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_permission(permission: Permission):
    """Dependency to require specific permission"""
    async def permission_checker(user: User = Depends(get_current_user)) -> User:
        if not user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value}"
            )
        return user
    
    return permission_checker


def require_role(role: Role):
    """Dependency to require specific role"""
    async def role_checker(user: User = Depends(get_current_user)) -> User:
        if not user.has_role(role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role required: {role.value}"
            )
        return user
    
    return role_checker


def require_any_permission(*permissions: Permission):
    """Dependency to require any of the specified permissions"""
    async def permission_checker(user: User = Depends(get_current_user)) -> User:
        if not user.has_any_permission(list(permissions)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user
    
    return permission_checker
