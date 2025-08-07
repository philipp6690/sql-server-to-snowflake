import pandas as pd
from typing import Generator, List, Optional
import pyodbc
from config.settings import TableConfig

class SQLExtractor:
    """Extract data from SQL Server."""
    
    def __init__(self, connection: pyodbc.Connection, table_config: TableConfig):
        """Initialize SQL extractor."""
        self.connection = connection
        self.table_config = table_config
        
    def extract_batch(
        self, 
        offset: Optional[int] = None,
        where_clause: Optional[str] = None
    ) -> Generator[pd.DataFrame, None, None]:
        """Extract data from SQL Server in batches."""
        columns_str = ", ".join(self.table_config.source_columns)
        query = f"SELECT {columns_str} FROM {self.table_config.source_table}"
        
        if where_clause:
            query += f" WHERE {where_clause}"
            
        # Use pandas to read data in chunks
        for chunk in pd.read_sql(
            query, 
            self.connection, 
            chunksize=self.table_config.batch_size
        ):
            yield chunk
    
    def get_row_count(self, where_clause: Optional[str] = None) -> int:
        """Get total row count for extraction."""
        query = f"SELECT COUNT(*) FROM {self.table_config.source_table}"
        if where_clause:
            query += f" WHERE {where_clause}"
            
        cursor = self.connection.cursor()
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        return result[0] if result else 0
