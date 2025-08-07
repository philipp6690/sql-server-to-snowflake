"""Configuration management for ETL pipeline."""

import os
from dataclasses import dataclass
from typing import List, Optional
import json

@dataclass
class SQLServerConfig:
    """SQL Server configuration."""
    server: str
    database: str
    username: str
    password: str
    driver: str = "ODBC Driver 17 for SQL Server"
    
    @classmethod
    def from_env(cls):
        """Load configuration from environment variables."""
        return cls(
            server=os.getenv("SQL_SERVER", "localhost\\SQLEXPRESS"),
            database=os.getenv("SQL_DATABASE"),
            username=os.getenv("SQL_USERNAME"),
            password=os.getenv("SQL_PASSWORD"),
            driver=os.getenv("SQL_DRIVER", "ODBC Driver 17 for SQL Server")
        )

@dataclass
class SnowflakeConfig:
    """Snowflake configuration."""
    account: str
    user: str
    password: str
    warehouse: str
    database: str
    schema: str
    role: str
    
    @classmethod
    def from_env(cls):
        """Load configuration from environment variables."""
        return cls(
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            schema=os.getenv("SNOWFLAKE_SCHEMA"),
            role=os.getenv("SNOWFLAKE_ROLE")
        )

@dataclass
class TableConfig:
    """Table configuration for ETL."""
    source_table: str
    source_columns: List[str]
    primary_key_columns: List[str]
    target_table: str
    batch_size: int = 10000
    
    @classmethod
    def from_json(cls, json_path: str):
        """Load table configuration from JSON file."""
        with open(json_path, 'r') as f:
            config = json.load(f)
        return cls(**config)

@dataclass
class ETLConfig:
    """Complete ETL configuration."""
    sql_server: SQLServerConfig
    snowflake: SnowflakeConfig
    table: TableConfig
    
    @classmethod
    def load(cls, table_config_path: Optional[str] = None):
        """Load complete configuration."""
        return cls(
            sql_server=SQLServerConfig.from_env(),
            snowflake=SnowflakeConfig.from_env(),
            table=TableConfig.from_json(table_config_path) if table_config_path 
                  else TableConfig.from_json("config/table_config.json")
        )
