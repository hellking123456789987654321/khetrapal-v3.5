"""
Cryptography and Security Utilities

Provides encryption, hashing, signing, and other cryptographic operations.
"""

import secrets
import hashlib
import base64
from typing import Tuple, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta


class PasswordHasher:
    """Secure password hashing using Argon2"""
    
    def __init__(self):
        self.pwd_context = CryptContext(
            schemes=["argon2", "bcrypt"],
            deprecated="auto",
            argon2__memory_cost=65536,
            argon2__time_cost=3,
            argon2__parallelism=4
        )
    
    def hash(self, password: str) -> str:
        """Hash a password"""
        return self.pwd_context.hash(password)
    
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against hash"""
        try:
            return self.pwd_context.verify(plain_password, hashed_password)
        except Exception:
            return False
    
    def needs_update(self, hashed_password: str) -> bool:
        """Check if password hash needs update"""
        return self.pwd_context.needs_update(hashed_password)


class AESEncryption:
    """AES-GCM encryption for data at rest"""
    
    def __init__(self, key: Optional[bytes] = None):
        """
        Initialize with encryption key
        
        Args:
            key: 32-byte key for AES-256. If None, generates new key.
        """
        if key is None:
            key = AESGCM.generate_key(bit_length=256)
        elif isinstance(key, str):
            # Derive key from string
            key = self._derive_key(key)
        
        self.cipher = AESGCM(key)
        self._key = key
    
    @staticmethod
    def _derive_key(password: str, salt: Optional[bytes] = None) -> bytes:
        """Derive encryption key from password using PBKDF2"""
        if salt is None:
            salt = b'supersoc_salt_v1'  # Should be unique per deployment
        
        kdf = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            iterations=100000,
            dklen=32
        )
        return kdf
    
    def encrypt(self, plaintext: bytes) -> bytes:
        """Encrypt data"""
        nonce = secrets.token_bytes(12)  # 96-bit nonce for GCM
        ciphertext = self.cipher.encrypt(nonce, plaintext, None)
        # Prepend nonce to ciphertext
        return nonce + ciphertext
    
    def decrypt(self, encrypted_data: bytes) -> bytes:
        """Decrypt data"""
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        plaintext = self.cipher.decrypt(nonce, ciphertext, None)
        return plaintext
    
    def encrypt_str(self, plaintext: str) -> str:
        """Encrypt string and return base64 encoded"""
        encrypted = self.encrypt(plaintext.encode('utf-8'))
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
    
    def decrypt_str(self, encrypted_str: str) -> str:
        """Decrypt base64 encoded string"""
        encrypted = base64.urlsafe_b64decode(encrypted_str.encode('utf-8'))
        plaintext = self.decrypt(encrypted)
        return plaintext.decode('utf-8')
    
    @property
    def key_b64(self) -> str:
        """Get base64 encoded key for storage"""
        return base64.urlsafe_b64encode(self._key).decode('utf-8')
    
    @classmethod
    def from_key_b64(cls, key_b64: str) -> 'AESEncryption':
        """Create instance from base64 encoded key"""
        key = base64.urlsafe_b64decode(key_b64.encode('utf-8'))
        return cls(key)


class RSAKeyPair:
    """RSA key pair for asymmetric encryption and signing"""
    
    def __init__(self, private_key=None, public_key=None):
        if private_key is None:
            # Generate new key pair
            self.private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=4096,
                backend=default_backend()
            )
            self.public_key = self.private_key.public_key()
        else:
            self.private_key = private_key
            self.public_key = public_key if public_key else private_key.public_key()
    
    def sign(self, data: bytes) -> bytes:
        """Sign data with private key"""
        signature = self.private_key.sign(
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature
    
    def verify(self, data: bytes, signature: bytes) -> bool:
        """Verify signature with public key"""
        try:
            self.public_key.verify(
                signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    def encrypt(self, plaintext: bytes) -> bytes:
        """Encrypt with public key"""
        ciphertext = self.public_key.encrypt(
            plaintext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return ciphertext
    
    def decrypt(self, ciphertext: bytes) -> bytes:
        """Decrypt with private key"""
        plaintext = self.private_key.decrypt(
            ciphertext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return plaintext
    
    def export_private_pem(self, password: Optional[str] = None) -> bytes:
        """Export private key as PEM"""
        if password:
            encryption = serialization.BestAvailableEncryption(password.encode())
        else:
            encryption = serialization.NoEncryption()
        
        return self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption
        )
    
    def export_public_pem(self) -> bytes:
        """Export public key as PEM"""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    
    @classmethod
    def load_private_pem(cls, pem_data: bytes, password: Optional[str] = None):
        """Load private key from PEM"""
        private_key = serialization.load_pem_private_key(
            pem_data,
            password=password.encode() if password else None,
            backend=default_backend()
        )
        return cls(private_key=private_key)
    
    @classmethod
    def load_public_pem(cls, pem_data: bytes):
        """Load public key from PEM"""
        public_key = serialization.load_pem_public_key(
            pem_data,
            backend=default_backend()
        )
        return cls(private_key=None, public_key=public_key)


class JWTManager:
    """JSON Web Token management"""
    
    def __init__(
        self,
        private_key: Optional[bytes] = None,
        public_key: Optional[bytes] = None,
        algorithm: str = "RS256",
        access_token_expire_minutes: int = 15,
        refresh_token_expire_days: int = 7
    ):
        self.algorithm = algorithm
        self.private_key = private_key
        self.public_key = public_key
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days
    
    def create_access_token(
        self,
        subject: str,
        additional_claims: Optional[dict] = None
    ) -> str:
        """Create access token"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        claims = {
            "sub": subject,
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        }
        
        if additional_claims:
            claims.update(additional_claims)
        
        return jwt.encode(claims, self.private_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, subject: str) -> str:
        """Create refresh token"""
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        
        claims = {
            "sub": subject,
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh"
        }
        
        return jwt.encode(claims, self.private_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> dict:
        """Verify and decode token"""
        try:
            payload = jwt.decode(
                token,
                self.public_key,
                algorithms=[self.algorithm]
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError as e:
            raise ValueError(f"Invalid token: {str(e)}")


class SecureRandom:
    """Cryptographically secure random generation"""
    
    @staticmethod
    def token(length: int = 32) -> str:
        """Generate random token"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def token_hex(length: int = 32) -> str:
        """Generate random hex token"""
        return secrets.token_hex(length)
    
    @staticmethod
    def token_bytes(length: int = 32) -> bytes:
        """Generate random bytes"""
        return secrets.token_bytes(length)
    
    @staticmethod
    def api_key() -> str:
        """Generate API key"""
        return f"soc_{secrets.token_urlsafe(32)}"
    
    @staticmethod
    def secret_key(length: int = 64) -> str:
        """Generate secret key"""
        return secrets.token_urlsafe(length)


class HashingUtility:
    """Various hashing utilities"""
    
    @staticmethod
    def sha256(data: bytes) -> str:
        """SHA-256 hash"""
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def sha512(data: bytes) -> str:
        """SHA-512 hash"""
        return hashlib.sha512(data).hexdigest()
    
    @staticmethod
    def file_hash(filepath: str, algorithm: str = "sha256") -> str:
        """Calculate file hash"""
        hash_obj = hashlib.new(algorithm)
        
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()
    
    @staticmethod
    def hmac_sha256(key: bytes, data: bytes) -> str:
        """HMAC-SHA256"""
        import hmac
        return hmac.new(key, data, hashlib.sha256).hexdigest()


# Singleton instances
password_hasher = PasswordHasher()
secure_random = SecureRandom()
hashing = HashingUtility()
