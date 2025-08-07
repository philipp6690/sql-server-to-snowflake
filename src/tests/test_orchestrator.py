import pytest
from unittest.mock import patch, MagicMock, Mock
import pandas as pd
from datetime import datetime
from config.settings import ETLConfig
from orchestrators.etl_orchestrator import ETLOrchestrator

class TestETLOrchestrator:
    """Test ETL orchestration."""
    
    @patch('orchestrators.etl_orchestrator.SnowflakeConnector')
    @patch('orchestrators.etl_orchestrator.SQLServerConnector')
    @patch('orchestrators.etl_orchestrator.SnowflakeLoader')
    @patch('orchestrators.etl_orchestrator.SQLExtractor')
    def test_successful_etl_run(
        self,
        mock_extractor_class,
        mock_loader_class,
        mock_sql_connector_class,
        mock_sf_connector_class,
        sql_config,
        snowflake_config,
        table_config,
        sample_dataframe
    ):
        """Test successful ETL pipeline execution."""
        # Setup mocks
        mock_sql_conn = MagicMock()
        mock_sf_conn = MagicMock()
        
        mock_sql_connector = MagicMock()
        mock_sql_connector.__enter__.return_value = mock_sql_conn
        mock_sql_connector.__exit__.return_value = None
        mock_sql_connector_class.return_value = mock_sql_connector
        
        mock_sf_connector = MagicMock()
        mock_sf_connector.__enter__.return_value = mock_sf_conn
        mock_sf_connector.__exit__.return_value = None
        mock_sf_connector_class.return_value = mock_sf_connector
        
        # Setup extractor mock
        mock_extractor = MagicMock()
        mock_extractor.get_row_count.return_value = 5
        mock_extractor.extract_batch.return_value = [
            sample_dataframe.iloc[:2],
            sample_dataframe.iloc[2:4],
            sample_dataframe.iloc[4:]
        ]
        mock_extractor_class.return_value = mock_extractor
        
        # Setup loader mock
        mock_loader = MagicMock()
        mock_loader.upsert_data.return_value = {
            'rows_processed': 2,
            'rows_updated': 0,
            'rows_inserted': 2
        }
        mock_loader_class.return_value = mock_loader
        
        # Create ETL config
        etl_config = ETLConfig(
            sql_server=sql_config,
            snowflake=snowflake_config,
            table=table_config
        )
        
        # Run orchestrator
        orchestrator = ETLOrchestrator(etl_config)
        metrics = orchestrator.run()
        
        # Assertions
        assert metrics['total_rows_processed'] == 5
        assert metrics['batches_processed'] == 3
        assert len(metrics['errors']) == 0
        assert metrics['start_time'] is not None
        assert metrics['end_time'] is not None
        
        # Verify methods were called
        mock_loader.create_table_if_not_exists.assert_called_once()
        assert mock_loader.upsert_data.call_count == 3  # 3 batches
