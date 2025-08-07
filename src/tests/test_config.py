"""Test configuration loading."""

import pytest
import json
import tempfile
import os
from unittest.mock import patch
from config.settings import SQLServerConfig, SnowflakeConfig, TableConfig, ETLConfig

class TestConfiguration:
    """Test configuration classes."""
    
    def test_table_config_from_json(self):
        """Test loading table configuration from JSON."""
        config_dict = {
            "source_table": "test_table",
            "source_columns": ["col1", "col2"],
            "primary_key_columns": ["col1"],
            "target_table": "target_table",
            "batch_size": 5000
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_dict, f)
            temp_file = f.name
        
        try:
            config = TableConfig.from_json(temp_file)
            assert config.source_table == "test_table"
            assert config.batch_size == 5000
            assert len(config.source_columns) == 2
        finally:
            os.unlink(temp_file)
    
    @patch.dict(os.environ, {
        'SQL_SERVER': 'test_server',
        'SQL_DATABASE': 'test_db',
        'SQL_USERNAME': 'test_user',
        'SQL_PASSWORD': 'test_pass'
    })
    def test_sql_config_from_env(self):
        """Test loading SQL Server config from environment."""
        config = SQLServerConfig.from_env()
        assert config.server == 'test_server'
        assert config.database == 'test_db'
        assert config.username == 'test_user'
        assert config.password == 'test_pass'