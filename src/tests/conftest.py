import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Mock external dependencies BEFORE importing our modules
sys.modules['snowflake'] = MagicMock()
sys.modules['snowflake.connector'] = MagicMock()
sys.modules['pyodbc'] = MagicMock()

import pytest
import pandas as pd
from datetime import datetime
from unittest.mock import Mock, patch
import json
import tempfile

# Now import our modules (after mocking dependencies)
from config.settings import TableConfig, SQLServerConfig, SnowflakeConfig

@pytest.fixture(autouse=True)
def mock_external_modules():
    """Automatically mock external modules for all tests."""
    # This ensures the mocked modules are available
    pass

@pytest.fixture
def sample_dataframe():
    """Create a sample DataFrame for testing."""
    return pd.DataFrame({
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'value': [100.5, 200.7, 150.3, 300.9, 250.1],
        'created_date': pd.date_range('2024-01-01', periods=5),
        'modified_date': pd.date_range('2024-01-15', periods=5)
    })

@pytest.fixture
def table_config():
    """Create a sample table configuration."""
    return TableConfig(
        source_table='test_source_table',
        source_columns=['id', 'name', 'value', 'created_date', 'modified_date'],
        primary_key_columns=['id'],
        target_table='test_target_table',
        batch_size=2
    )

@pytest.fixture
def sql_config():
    """Create a sample SQL Server configuration."""
    return SQLServerConfig(
        server='test_server',
        database='test_db',
        username='test_user',
        password='test_pass',
        driver='ODBC Driver 17 for SQL Server'
    )

@pytest.fixture
def snowflake_config():
    """Create a sample Snowflake configuration."""
    return SnowflakeConfig(
        account='test_account',
        user='test_user',
        password='test_pass',
        warehouse='test_warehouse',
        database='test_database',
        schema='test_schema',
        role='test_role'
    )

@pytest.fixture
def mock_sql_connection():
    """Create a mock SQL Server connection."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn

@pytest.fixture
def mock_snowflake_connection():
    """Create a mock Snowflake connection."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn
