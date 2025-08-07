import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from extractors.sql_extractor import SQLExtractor

class TestSQLExtractor:
    """Test SQL Server data extraction."""
    
    @patch('pandas.read_sql')
    def test_extract_batch(self, mock_read_sql, mock_sql_connection, table_config, sample_dataframe):
        """Test batch extraction from SQL Server."""
        # Setup mock to return data in chunks
        chunk1 = sample_dataframe.iloc[:2]
        chunk2 = sample_dataframe.iloc[2:4]
        chunk3 = sample_dataframe.iloc[4:]
        
        mock_read_sql.return_value = iter([chunk1, chunk2, chunk3])
        
        # Test extraction
        extractor = SQLExtractor(mock_sql_connection, table_config)
        batches = list(extractor.extract_batch())
        
        # Assertions
        assert len(batches) == 3
        assert len(batches[0]) == 2  # First batch size
        assert len(batches[1]) == 2  # Second batch size
        assert len(batches[2]) == 1  # Last batch size
        
        # Verify SQL query
        mock_read_sql.assert_called_once()
        call_args = mock_read_sql.call_args
        
        query = call_args[0][0]
        assert 'SELECT' in query
        assert 'test_source_table' in query
        assert all(col in query for col in table_config.source_columns)
    
    def test_get_row_count(self, mock_sql_connection, table_config):
        """Test getting row count from source table."""
        # Setup mock cursor
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (100,)
        mock_sql_connection.cursor.return_value = mock_cursor
        
        # Test row count
        extractor = SQLExtractor(mock_sql_connection, table_config)
        count = extractor.get_row_count()
        
        # Assertions
        assert count == 100
        mock_cursor.execute.assert_called_once()
        
        query = mock_cursor.execute.call_args[0][0]
        assert 'COUNT(*)' in query
        assert 'test_source_table' in query