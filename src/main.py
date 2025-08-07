import argparse
import sys
from pathlib import Path
from utils.logger import ETLLogger
from config.settings import ETLConfig
from orchestrators.etl_orchestrator import ETLOrchestrator

def main():
    """Main ETL execution function."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='SQL Server to Snowflake ETL Pipeline')
    parser.add_argument(
        '--config', 
        type=str, 
        help='Path to table configuration JSON file',
        default='config/table_config.json'
    )
    parser.add_argument(
        '--where', 
        type=str, 
        help='Optional WHERE clause for filtering source data',
        default=None
    )
    parser.add_argument(
        '--log-level', 
        type=str, 
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logger = ETLLogger.setup_logger(
        name='etl_pipeline',
        level=getattr(logging, args.log_level)
    )
    
    try:
        # Load configuration
        logger.info("Loading configuration")
        config = ETLConfig.load(args.config)
        
        # Initialize and run orchestrator
        orchestrator = ETLOrchestrator(config, logger)
        metrics = orchestrator.run(where_clause=args.where)
        
        # Exit successfully
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    import logging
    main()