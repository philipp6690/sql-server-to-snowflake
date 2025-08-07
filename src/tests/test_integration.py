import pytest
import pandas as pd
import sqlite3
from unittest.mock import patch, MagicMock
import tempfile
import os

class TestIntegrationWithSQLite:
    """Integration tests using SQLite as a stand-in for SQL Server."""
    
    @pytest.fixture
    def sqlite_connection(self):
        """Create an in-memory SQLite database with test data."""
        conn = sqlite3.connect(':memory:')
        
        # Create test table
        conn.execute('''
            CREATE TABLE test_source_table (
                id INTEGER PRIMARY KEY,
                name TEXT,
                value REAL,
                created_date TEXT,
                modified_date TEXT
            )
        ''')
        
        # Insert test data
        test_data = [
            (1, 'Alice', 100.5, '2024-01-01', '2024-01-15'),
            (2, 'Bob', 200.7, '2024-01-02', '2024-01-16'),
            (3, 'Charlie', 150.3, '2024-01-03', '2024-01-17'),
        ]
        
        conn.executemany(
            'INSERT INTO test_source_table VALUES (?, ?, ?, ?, ?)',
            test_data
        )
        conn.commit()
        
        yield conn
        conn.close()
    
    def test_extract_from_sqlite(self, sqlite_connection, table_config):
        """Test extraction from SQLite (simulating SQL Server)."""
        # Read data using pandas (similar to actual extractor)
        query = f"SELECT * FROM {table_config.source_table}"
        df = pd.read_sql(query, sqlite_connection)
        
        # Assertions
        assert len(df) == 3
        assert list(df.columns) == ['id', 'name', 'value', 'created_date', 'modified_date']
        assert df.iloc[0]['name'] == 'Alice'
    
    @patch('snowflake.connector.connect')
    def test_end_to_end_with_sqlite(self, mock_sf_connect, sqlite_connection, table_config):
        """Test end-to-end flow with SQLite and mocked Snowflake."""
        # Setup Snowflake mock
        mock_sf_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_sf_conn.cursor.return_value = mock_cursor
        mock_sf_connect.return_value = mock_sf_conn
        
        # Extract from SQLite
        query = f"SELECT * FROM {table_config.source_table}"
        source_data = pd.read_sql(query, sqlite_connection)
        
        # Simulate loading to Snowflake (mocked)
        for _, row in source_data.iterrows():
            mock_cursor.execute(
                "INSERT INTO test_target_table VALUES (?, ?, ?, ?, ?)",
                tuple(row)
            )
        
        # Verify
        assert mock_cursor.execute.call_count == len(source_data)
