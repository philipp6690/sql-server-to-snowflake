import snowflake.connector
from typing import Optional
from connectors.base import BaseConnector
from config.settings import SnowflakeConfig

class SnowflakeConnector(BaseConnector):
    """Snowflake data warehouse connector."""
    
    def __init__(self, config: SnowflakeConfig):
        """Initialize Snowflake connector."""
        self.config = config
        self.connection: Optional[snowflake.connector.SnowflakeConnection] = None
        
    def connect(self) -> snowflake.connector.SnowflakeConnection:
        """Establish connection to Snowflake."""
        if not self.connection:
            conn_params = {
                "user": self.config.user,
                "account": self.config.account,
                "warehouse": self.config.warehouse,
                "database": self.config.database,
                "schema": self.config.schema,
                "role": self.config.role,
                "password": self.config.password
            }
            self.connection = snowflake.connector.connect(**conn_params)
        return self.connection
    
    def disconnect(self) -> None:
        """Close Snowflake connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
