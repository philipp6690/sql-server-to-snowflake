"""SQL Server connector module."""

import pyodbc
from typing import Optional
from connectors.base import BaseConnector
from config.settings import SQLServerConfig

class SQLServerConnector(BaseConnector):
    """SQL Server database connector."""
    
    def __init__(self, config: SQLServerConfig):
        """Initialize SQL Server connector."""
        self.config = config
        self.connection: Optional[pyodbc.Connection] = None
        
    def connect(self) -> pyodbc.Connection:
        """Establish connection to SQL Server."""
        conn_string = (
            f"DRIVER={{{self.config.driver}}};"
            f"SERVER={self.config.server};"
            f"DATABASE={self.config.database};"
            f"UID={self.config.username};"
            f"PWD={self.config.password};"
            "Trusted_Connection=no;"
        )
        self.connection = pyodbc.connect(conn_string)
        return self.connection
    
    def disconnect(self) -> None:
        """Close SQL Server connection."""
        if self.connection:
            self.connection.close()
            self.connection = None