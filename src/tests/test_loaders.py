import pytest
import pandas as pd
from unittest.mock import MagicMock, call
from datetime import datetime
from loaders.snowflake_loader import SnowflakeLoader

class TestSnowflakeLoader:
    """Test Snowflake data loading."""
    
    def test_create_table_if_not_exists(self, mock_snowflake_connection, table_config):
        """Test table creation in Snowflake."""
        mock_cursor = MagicMock()
        mock_snowflake_connection.cursor.return_value = mock_cursor
        
        loader = SnowflakeLoader(mock_snowflake_connection, table_config)
        loader.create_table_if_not_exists()
        
        # Verify CREATE TABLE was called
        mock_cursor.execute.assert_called_once()
        create_sql = mock_cursor.execute.call_args[0][0]
        
        assert 'CREATE TABLE IF NOT EXISTS' in create_sql
        assert 'test_target_table' in create_sql
        assert 'PRIMARY KEY' in create_sql
        assert 'id' in create_sql  # Primary key column
    
    def test_upsert_data(self, mock_snowflake_connection, table_config, sample_dataframe):
        """Test data upsert operation."""
        mock_cursor = MagicMock()
        mock_snowflake_connection.cursor.return_value = mock_cursor
        
        loader = SnowflakeLoader(mock_snowflake_connection, table_config)
        
        # Test upsert
        result = loader.upsert_data(sample_dataframe.iloc[:2])  # Use first 2 rows
        
        # Verify the sequence of operations
        calls = mock_cursor.execute.call_args_list
        
        # Should have: CREATE TEMP TABLE, INSERT (via executemany), MERGE, DROP TEMP
        assert len(calls) >= 3  # At least these operations
        
        # Check for MERGE statement
        merge_found = False
        for call_item in calls:
            sql = call_item[0][0]
            if 'MERGE INTO' in sql:
                merge_found = True
                assert 'test_target_table' in sql
                assert 'WHEN MATCHED THEN UPDATE' in sql
                assert 'WHEN NOT MATCHED THEN INSERT' in sql
        
        assert merge_found, "MERGE statement not found"
        
        # Verify commit was called
        mock_snowflake_connection.commit.assert_called_once()
