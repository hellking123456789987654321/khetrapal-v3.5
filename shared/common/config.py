"""
Configuration Management

Centralized configuration management with support for multiple sources:
- Environment variables
- Configuration files (YAML, JSON)
- Secrets management systems (Vault)
- Command-line arguments

Uses Pydantic for validation and type safety.
"""

import os
import json
import yaml
from pathlib import Path
from typing import Any, Dict, Optional, List
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from enum import Enum


class Environment(str, Enum):
    """Deployment environment"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"


class LogLevel(str, Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class BaseConfig(BaseSettings):
    """Base configuration class with common settings"""
    
    # Environment
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        env="ENVIRONMENT"
    )
    
    # Service Identity
    service_name: str = Field(..., env="SERVICE_NAME")
    service_version: str = Field(default="1.0.0", env="SERVICE_VERSION")
    service_instance_id: Optional[str] = Field(default=None, env="SERVICE_INSTANCE_ID")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_workers: int = Field(default=4, env="API_WORKERS")
    api_timeout: int = Field(default=60, env="API_TIMEOUT")
    api_cors_origins: List[str] = Field(
        default=["*"],
        env="API_CORS_ORIGINS"
    )
    
    # Logging
    log_level: LogLevel = Field(default=LogLevel.INFO, env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    log_output: str = Field(default="stdout", env="LOG_OUTPUT")
    
    # Database - PostgreSQL
    postgres_host: str = Field(..., env="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, env="POSTGRES_PORT")
    postgres_db: str = Field(..., env="POSTGRES_DB")
    postgres_user: str = Field(..., env="POSTGRES_USER")
    postgres_password: str = Field(..., env="POSTGRES_PASSWORD")
    postgres_pool_size: int = Field(default=20, env="POSTGRES_POOL_SIZE")
    postgres_max_overflow: int = Field(default=10, env="POSTGRES_MAX_OVERFLOW")
    postgres_ssl_mode: str = Field(default="require", env="POSTGRES_SSL_MODE")
    
    # Database - ClickHouse
    clickhouse_host: str = Field(..., env="CLICKHOUSE_HOST")
    clickhouse_port: int = Field(default=9000, env="CLICKHOUSE_PORT")
    clickhouse_db: str = Field(default="events", env="CLICKHOUSE_DB")
    clickhouse_user: str = Field(default="default", env="CLICKHOUSE_USER")
    clickhouse_password: str = Field(default="", env="CLICKHOUSE_PASSWORD")
    
    # Redis
    redis_host: str = Field(..., env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    redis_db: int = Field(default=0, env="REDIS_DB")
    redis_pool_size: int = Field(default=50, env="REDIS_POOL_SIZE")
    redis_ssl: bool = Field(default=False, env="REDIS_SSL")
    
    # Kafka
    kafka_brokers: List[str] = Field(..., env="KAFKA_BROKERS")
    kafka_security_protocol: str = Field(default="PLAINTEXT", env="KAFKA_SECURITY_PROTOCOL")
    kafka_sasl_mechanism: Optional[str] = Field(default=None, env="KAFKA_SASL_MECHANISM")
    kafka_sasl_username: Optional[str] = Field(default=None, env="KAFKA_SASL_USERNAME")
    kafka_sasl_password: Optional[str] = Field(default=None, env="KAFKA_SASL_PASSWORD")
    kafka_consumer_group: str = Field(..., env="KAFKA_CONSUMER_GROUP")
    
    # OpenSearch
    opensearch_host: str = Field(..., env="OPENSEARCH_HOST")
    opensearch_port: int = Field(default=9200, env="OPENSEARCH_PORT")
    opensearch_user: Optional[str] = Field(default=None, env="OPENSEARCH_USER")
    opensearch_password: Optional[str] = Field(default=None, env="OPENSEARCH_PASSWORD")
    opensearch_ssl: bool = Field(default=True, env="OPENSEARCH_SSL")
    opensearch_verify_certs: bool = Field(default=True, env="OPENSEARCH_VERIFY_CERTS")
    
    # Security
    secret_key: str = Field(..., env="SECRET_KEY")
    jwt_algorithm: str = Field(default="RS256", env="JWT_ALGORITHM")
    jwt_private_key_path: Optional[Path] = Field(default=None, env="JWT_PRIVATE_KEY_PATH")
    jwt_public_key_path: Optional[Path] = Field(default=None, env="JWT_PUBLIC_KEY_PATH")
    jwt_access_token_expire_minutes: int = Field(default=15, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(default=7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    
    # Encryption
    encryption_key: Optional[str] = Field(default=None, env="ENCRYPTION_KEY")
    encryption_algorithm: str = Field(default="AES-256-GCM", env="ENCRYPTION_ALGORITHM")
    
    # Service Mesh
    service_mesh_enabled: bool = Field(default=True, env="SERVICE_MESH_ENABLED")
    mtls_enabled: bool = Field(default=True, env="MTLS_ENABLED")
    mtls_cert_path: Optional[Path] = Field(default=None, env="MTLS_CERT_PATH")
    mtls_key_path: Optional[Path] = Field(default=None, env="MTLS_KEY_PATH")
    mtls_ca_path: Optional[Path] = Field(default=None, env="MTLS_CA_PATH")
    
    # Observability
    tracing_enabled: bool = Field(default=True, env="TRACING_ENABLED")
    tracing_endpoint: Optional[str] = Field(default=None, env="TRACING_ENDPOINT")
    tracing_sample_rate: float = Field(default=0.1, env="TRACING_SAMPLE_RATE")
    
    metrics_enabled: bool = Field(default=True, env="METRICS_ENABLED")
    metrics_port: int = Field(default=9090, env="METRICS_PORT")
    
    # AI/ML
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.7, env="OPENAI_TEMPERATURE")
    openai_max_tokens: int = Field(default=2000, env="OPENAI_MAX_TOKENS")
    
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-3-opus-20240229", env="ANTHROPIC_MODEL")
    
    # Feature Flags
    autonomous_mode_enabled: bool = Field(default=False, env="AUTONOMOUS_MODE_ENABLED")
    auto_response_enabled: bool = Field(default=False, env="AUTO_RESPONSE_ENABLED")
    human_approval_required: bool = Field(default=True, env="HUMAN_APPROVAL_REQUIRED")
    
    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    rate_limit_requests_per_minute: int = Field(default=1000, env="RATE_LIMIT_REQUESTS_PER_MINUTE")
    
    # Vault Integration
    vault_enabled: bool = Field(default=False, env="VAULT_ENABLED")
    vault_addr: Optional[str] = Field(default=None, env="VAULT_ADDR")
    vault_token: Optional[str] = Field(default=None, env="VAULT_TOKEN")
    vault_namespace: Optional[str] = Field(default=None, env="VAULT_NAMESPACE")
    
    @validator("kafka_brokers", pre=True)
    def parse_kafka_brokers(cls, v):
        """Parse Kafka brokers from comma-separated string"""
        if isinstance(v, str):
            return [broker.strip() for broker in v.split(",")]
        return v
    
    @validator("api_cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @property
    def postgres_url(self) -> str:
        """Generate PostgreSQL connection URL"""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
            f"?sslmode={self.postgres_ssl_mode}"
        )
    
    @property
    def redis_url(self) -> str:
        """Generate Redis connection URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == Environment.PRODUCTION
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == Environment.DEVELOPMENT
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


class ConfigManager:
    """Configuration manager with support for multiple sources"""
    
    def __init__(self, config_class=BaseConfig):
        self.config_class = config_class
        self._config: Optional[BaseConfig] = None
    
    def load(
        self,
        config_file: Optional[Path] = None,
        env_file: Optional[Path] = None,
        **overrides
    ) -> BaseConfig:
        """
        Load configuration from multiple sources
        
        Priority (highest to lowest):
        1. Explicit overrides
        2. Environment variables
        3. Configuration file
        4. Default values
        """
        config_data = {}
        
        # Load from config file
        if config_file and config_file.exists():
            with open(config_file, 'r') as f:
                if config_file.suffix == '.json':
                    config_data.update(json.load(f))
                elif config_file.suffix in ['.yaml', '.yml']:
                    config_data.update(yaml.safe_load(f))
        
        # Update with overrides
        config_data.update(overrides)
        
        # Create config instance (will also read from environment)
        if env_file:
            self._config = self.config_class(_env_file=str(env_file), **config_data)
        else:
            self._config = self.config_class(**config_data)
        
        return self._config
    
    @property
    def config(self) -> BaseConfig:
        """Get loaded configuration"""
        if self._config is None:
            raise RuntimeError("Configuration not loaded. Call load() first.")
        return self._config
    
    def reload(self) -> BaseConfig:
        """Reload configuration"""
        self._config = None
        return self.load()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key"""
        return getattr(self.config, key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value (runtime only)"""
        setattr(self.config, key, value)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return self.config.dict()
    
    def to_json(self) -> str:
        """Convert configuration to JSON string"""
        return self.config.json()


# Global configuration manager instance
config_manager = ConfigManager()


def get_config() -> BaseConfig:
    """Get global configuration instance"""
    return config_manager.config


def load_config(
    config_file: Optional[Path] = None,
    env_file: Optional[Path] = None,
    **overrides
) -> BaseConfig:
    """Load and return configuration"""
    return config_manager.load(config_file, env_file, **overrides)
