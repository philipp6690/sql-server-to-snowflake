import pytest
from unittest.mock import patch, MagicMock
import pyodbc
import snowflake.connector
from connectors.sql_server import SQLServerConnector
from connectors.snowflake import SnowflakeConnector

class TestSQLServerConnector:
    """Test SQL Server connector."""
    
    @patch('pyodbc.connect')
    def test_connect_success(self, mock_connect, sql_config):
        """Test successful SQL Server connection."""
        # Setup mock
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        # Test connection
        connector = SQLServerConnector(sql_config)
        conn = connector.connect()
        
        # Assertions
        assert conn == mock_connection
        mock_connect.assert_called_once()
        
        # Verify connection string
        call_args = mock_connect.call_args[0][0]
        assert 'test_server' in call_args
        assert 'test_db' in call_args
    
    @patch('pyodbc.connect')
    def test_connect_failure(self, mock_connect, sql_config):
        """Test SQL Server connection failure."""
        # Setup mock to raise exception
        mock_connect.side_effect = Exception("Connection failed")
        
        # Test connection
        connector = SQLServerConnector(sql_config)
        
        with pytest.raises(Exception) as exc_info:
            connector.connect()
        
        assert "Connection failed" in str(exc_info.value)
    
    @patch('pyodbc.connect')
    def test_context_manager(self, mock_connect, sql_config):
        """Test connector as context manager."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        connector = SQLServerConnector(sql_config)
        
        with connector as conn:
            assert conn == mock_connection
            assert mock_connection.close.called == False
        
        # Verify connection was closed
        mock_connection.close.assert_called_once()

class TestSnowflakeConnector:
    """Test Snowflake connector."""
    
    @patch('connectors.snowflake.snowflake.connector.connect')
    def test_connect_success(self, mock_connect, snowflake_config):
        """Test successful Snowflake connection."""
        mock_connection = MagicMock()
        mock_connect.return_value = mock_connection
        
        connector = SnowflakeConnector(snowflake_config)
        conn = connector.connect()
        
        assert conn == mock_connection
        mock_connect.assert_called_once_with(
            user='test_user',
            account='test_account',
            warehouse='test_warehouse',
            database='test_database',
            schema='test_schema',
            role='test_role',
            password='test_pass'
        )
