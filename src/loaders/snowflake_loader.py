import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
import snowflake.connector
from config.settings import TableConfig

class SnowflakeLoader:
    """Load data into Snowflake warehouse."""
    
    def __init__(self, connection: snowflake.connector.SnowflakeConnection, table_config: TableConfig):
        """Initialize Snowflake loader."""
        self.connection = connection
        self.table_config = table_config
        
    def create_table_if_not_exists(self, column_types: Dict[str, str] = None):
        """Create target table if it doesn't exist."""
        cursor = self.connection.cursor()
        
        if column_types is None:
            # Default to VARCHAR for all columns
            column_types = {col: "VARCHAR(255)" for col in self.table_config.source_columns}
        
        columns_def = []
        for col in self.table_config.source_columns:
            col_type = column_types.get(col, "VARCHAR(255)")
            if col in self.table_config.primary_key_columns:
                columns_def.append(f"{col} {col_type} NOT NULL")
            else:
                columns_def.append(f"{col} {col_type}")
        
        pk_def = ""
        if self.table_config.primary_key_columns:
            pk_def = f", PRIMARY KEY ({', '.join(self.table_config.primary_key_columns)})"
        
        create_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.table_config.target_table} (
            {', '.join(columns_def)}
            {pk_def}
        )
        """
        
        cursor.execute(create_sql)
        cursor.close()
    
    def upsert_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform upsert operation on Snowflake table."""
        cursor = self.connection.cursor()
        temp_table = f"{self.table_config.target_table}_TEMP_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        try:
            # Create temporary table
            self._create_temp_table(cursor, temp_table)
            
            # Load data into temp table
            rows_inserted = self._load_to_temp_table(cursor, temp_table, df)
            
            # Perform merge
            rows_updated, rows_inserted_final = self._merge_tables(cursor, temp_table)
            
            # Drop temp table
            cursor.execute(f"DROP TABLE IF EXISTS {temp_table}")
            
            # Commit transaction
            self.connection.commit()
            
            return {
                "rows_processed": len(df),
                "rows_updated": rows_updated,
                "rows_inserted": rows_inserted_final
            }
            
        except Exception as e:
            self.connection.rollback()
            raise e
        finally:
            cursor.close()
    
    def _create_temp_table(self, cursor, temp_table: str):
        """Create temporary table with same structure as target."""
        cursor.execute(f"""
            CREATE TEMPORARY TABLE {temp_table} 
            LIKE {self.table_config.target_table}
        """)
    
    def _load_to_temp_table(self, cursor, temp_table: str, df: pd.DataFrame) -> int:
        """Load DataFrame into temporary table."""
        records = df.to_dict('records')
        rows_to_insert = []
        
        for record in records:
            row = tuple(record.get(col, None) for col in self.table_config.source_columns)
            rows_to_insert.append(row)
        
        placeholders = ', '.join(['%s'] * len(self.table_config.source_columns))
        insert_sql = f"""
            INSERT INTO {temp_table} ({', '.join(self.table_config.source_columns)}) 
            VALUES ({placeholders})
        """
        
        cursor.executemany(insert_sql, rows_to_insert)
        return len(rows_to_insert)
    
    def _merge_tables(self, cursor, temp_table: str) -> tuple:
        """Perform merge operation between temp and target tables."""
        merge_condition = " AND ".join([
            f"t.{pk} = s.{pk}" for pk in self.table_config.primary_key_columns
        ])
        
        update_columns = [
            col for col in self.table_config.source_columns 
            if col not in self.table_config.primary_key_columns
        ]
        
        update_clause = ", ".join([f"t.{col} = s.{col}" for col in update_columns])
        
        merge_sql = f"""
        MERGE INTO {self.table_config.target_table} t
        USING {temp_table} s
        ON {merge_condition}
        WHEN MATCHED THEN UPDATE SET {update_clause}
        WHEN NOT MATCHED THEN INSERT ({', '.join(self.table_config.source_columns)})
            VALUES ({', '.join([f's.{col}' for col in self.table_config.source_columns])})
        """
        
        result = cursor.execute(merge_sql)
        # Parse merge results (this varies by Snowflake version)
        return 0, 0  # Placeholder - implement actual parsing
