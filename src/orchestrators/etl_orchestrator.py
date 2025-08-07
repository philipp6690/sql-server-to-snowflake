from datetime import datetime
from typing import Optional
import logging
from config.settings import ETLConfig
from connectors.sql_server import SQLServerConnector
from connectors.snowflake import SnowflakeConnector
from extractors.sql_extractor import SQLExtractor
from loaders.snowflake_loader import SnowflakeLoader

class ETLOrchestrator:
    """Orchestrate the ETL pipeline."""
    
    def __init__(self, config: ETLConfig, logger: Optional[logging.Logger] = None):
        """Initialize ETL orchestrator."""
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.metrics = {
            "start_time": None,
            "end_time": None,
            "total_rows_processed": 0,
            "batches_processed": 0,
            "errors": []
        }
        
    def run(self, where_clause: Optional[str] = None) -> dict:
        """Execute the complete ETL pipeline."""
        self.metrics["start_time"] = datetime.now()
        self.logger.info(f"Starting ETL process at {self.metrics['start_time']}")
        
        try:
            # Initialize connectors
            sql_connector = SQLServerConnector(self.config.sql_server)
            sf_connector = SnowflakeConnector(self.config.snowflake)
            
            with sql_connector as sql_conn, sf_connector as sf_conn:
                # Initialize extractor and loader
                extractor = SQLExtractor(sql_conn, self.config.table)
                loader = SnowflakeLoader(sf_conn, self.config.table)
                
                # Prepare target table
                self.logger.info("Preparing target table in Snowflake")
                loader.create_table_if_not_exists()
                
                # Get total row count for progress tracking
                total_rows = extractor.get_row_count(where_clause)
                self.logger.info(f"Total rows to process: {total_rows}")
                
                # Process data in batches
                for batch_num, batch_df in enumerate(extractor.extract_batch(where_clause=where_clause)):
                    if batch_df.empty:
                        continue
                    
                    self.logger.info(f"Processing batch {batch_num + 1} with {len(batch_df)} rows")
                    
                    # Load batch to Snowflake
                    load_metrics = loader.upsert_data(batch_df)
                    
                    # Update metrics
                    self.metrics["total_rows_processed"] += len(batch_df)
                    self.metrics["batches_processed"] += 1
                    
                    # Log progress
                    progress = (self.metrics["total_rows_processed"] / total_rows * 100) if total_rows > 0 else 0
                    self.logger.info(f"Progress: {progress:.2f}% complete")
                
                self.metrics["end_time"] = datetime.now()
                self.metrics["duration"] = str(self.metrics["end_time"] - self.metrics["start_time"])
                
                self.logger.info(f"ETL process completed successfully")
                self.logger.info(f"Metrics: {self.metrics}")
                
                return self.metrics
                
        except Exception as e:
            self.logger.error(f"ETL process failed: {str(e)}")
            self.metrics["errors"].append(str(e))
            raise

