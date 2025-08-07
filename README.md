# SQL Server to Snowflake ETL Pipeline

A modular, production-ready ETL pipeline for extracting data from Microsoft SQL Server Express and loading it into Snowflake Data Warehouse with upsert capabilities.

## 🚀 Features

- **Modular Architecture**: Clean separation of concerns with dedicated modules for configuration, extraction, transformation, and loading
- **Batch Processing**: Efficient memory management through configurable batch sizes
- **Upsert Pattern**: Intelligent merge operations to handle both inserts and updates
- **Robust Error Handling**: Comprehensive logging and transaction management
- **Configuration Management**: Environment-based secrets and JSON-based table mappings
- **Progress Tracking**: Real-time progress monitoring and metrics collection
- **CLI Interface**: Command-line arguments for runtime customization
- **Context Managers**: Automatic resource cleanup for database connections

## 📋 Prerequisites

- Python 3.8 or higher
- Microsoft SQL Server Express (or any SQL Server edition)
- Snowflake account with appropriate permissions
- ODBC Driver 17 for SQL Server (or compatible version)

## 🛠️ Installation

1. **Clone the repository**

```bash
git clone https://github.com/your-org/sql-snowflake-etl.git
cd sql-snowflake-etl
```

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Install ODBC Driver for SQL Server** (if not already installed)

- **Windows**: Download from [Microsoft's official site](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- **Linux**:

```bash
# Ubuntu/Debian
curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add -
curl https://packages.microsoft.com/config/ubuntu/20.04/prod.list > /etc/apt/sources.list.d/mssql-release.list
apt-get update
ACCEPT_EULA=Y apt-get install -y msodbcsql17
```

- **macOS**:

```bash
brew tap microsoft/mssql-release https://github.com/Microsoft/homebrew-mssql-release
brew update
HOMEBREW_NO_ENV_FILTERING=1 ACCEPT_EULA=Y brew install msodbcsql17
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root or export the following environment variables:

```bash
# SQL Server Configuration
SQL_SERVER=localhost\SQLEXPRESS
SQL_DATABASE=your_database
SQL_USERNAME=your_username
SQL_PASSWORD=your_password
SQL_DRIVER=ODBC Driver 17 for SQL Server  # Optional, defaults to this

# Snowflake Configuration
SNOWFLAKE_ACCOUNT=your_account.region  # e.g., xy12345.us-east-1
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=your_database
SNOWFLAKE_SCHEMA=your_schema
SNOWFLAKE_ROLE=your_role
```

### Table Configuration

Create a JSON configuration file for each table you want to sync:

**config/table_config.json**

```json
{
  "source_table": "dbo.customers",
  "source_columns": [
    "customer_id",
    "customer_name",
    "email",
    "phone",
    "created_date",
    "modified_date"
  ],
  "primary_key_columns": ["customer_id"],
  "target_table": "DIM_CUSTOMERS",
  "batch_size": 10000
}
```

## 📁 Project Structure

```
etl_project/
├── config/
│   ├── __init__.py
│   ├── settings.py          # Configuration management
│   └── table_config.json    # Table mapping configuration
├── connectors/
│   ├── __init__.py
│   ├── base.py             # Abstract base connector
│   ├── sql_server.py       # SQL Server connector
│   └── snowflake.py        # Snowflake connector
├── extractors/
│   ├── __init__.py
│   └── sql_extractor.py    # SQL Server data extraction
├── loaders/
│   ├── __init__.py
│   └── snowflake_loader.py # Snowflake data loading
├── orchestrators/
│   ├── __init__.py
│   └── etl_orchestrator.py # ETL pipeline orchestration
├── utils/
│   ├── __init__.py
│   └── logger.py           # Logging utilities
├── logs/                   # Log files directory (auto-created)
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in version control)
└── README.md              # This file
```

## 🚦 Usage

### Production Deployment Steps

1. **Set Environment Variables**
```bash
# SQL Server credentials
export SQL_SERVER="your-sql-server.database.windows.net"
export SQL_DATABASE="your_database"
export SQL_USERNAME="your_username"
export SQL_PASSWORD="your_password"

# Snowflake credentials
export SNOWFLAKE_ACCOUNT="your_account"
export SNOWFLAKE_USER="your_user"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_WAREHOUSE="your_warehouse"
export SNOWFLAKE_DATABASE="your_database"
export SNOWFLAKE_SCHEMA="your_schema"
export SNOWFLAKE_ROLE="your_role"
```

2. **Create Table Configuration** (config/customers_table.json)
```json
{
  "source_table": "dbo.customers",
  "source_columns": ["id", "name", "email", "created_date", "modified_date"],
  "primary_key_columns": ["id"],
  "target_table": "DIM_CUSTOMERS",
  "batch_size": 10000
}
```

3. **Run the ETL**
```bash
# Basic execution
python main.py --config config/customers_table.json

# With filtering for incremental loads
python main.py --config config/customers_table.json --where "modified_date >= '2024-01-01'"

# With debug logging
python main.py --config config/customers_table.json --log-level DEBUG
```

### Basic Usage

Run the ETL pipeline with default settings:

```bash
python main.py
```

### Advanced Usage

```bash
# Use a custom table configuration
python main.py --config config/orders_table.json

# Filter source data with WHERE clause
python main.py --where "created_date >= '2024-01-01'"

# Set logging level to DEBUG
python main.py --log-level DEBUG

# Combine multiple options
python main.py --config config/products.json --where "active = 1" --log-level INFO
```

### Command-Line Arguments

| Argument      | Description                                     | Default                    | Example                       |
| ------------- | ----------------------------------------------- | -------------------------- | ----------------------------- |
| `--config`    | Path to table configuration JSON                | `config/table_config.json` | `--config config/custom.json` |
| `--where`     | SQL WHERE clause for filtering source data      | None                       | `--where "status = 'active'"` |
| `--log-level` | Logging verbosity (DEBUG, INFO, WARNING, ERROR) | INFO                       | `--log-level DEBUG`           |

## 🔄 ETL Process Flow

1. **Configuration Loading**: Load settings from environment and JSON files
2. **Connection Establishment**: Connect to both SQL Server and Snowflake
3. **Table Preparation**: Create target table in Snowflake if it doesn't exist
4. **Data Extraction**: Read data from SQL Server in configurable batches
5. **Data Loading**:
   - Create temporary table in Snowflake
   - Load batch data into temporary table
   - Perform MERGE operation (upsert)
   - Clean up temporary table
6. **Progress Tracking**: Log progress and collect metrics
7. **Resource Cleanup**: Close all database connections

## 📊 Monitoring and Logging

### Log Files

- Location: `logs/` directory
- Format: `etl_YYYYMMDD_HHMMSS.log`
- Contains detailed execution information, progress updates, and any errors

### Metrics Collected

- Start and end times
- Total rows processed
- Number of batches processed
- Rows inserted vs updated
- Processing duration
- Error messages (if any)

## 🧪 Testing

### Unit Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=html
```

### Integration Tests

```bash
# Test with a small dataset
python main.py --config config/test_table.json --where "ROWNUM <= 100"
```

## 🔧 Extending the Pipeline

### Adding New Data Sources

1. Create a new connector in `connectors/`:

```python
from connectors.base import BaseConnector

class MySQLConnector(BaseConnector):
    def connect(self):
        # Implementation
        pass

    def disconnect(self):
        # Implementation
        pass
```

2. Create a corresponding extractor in `extractors/`:

```python
class MySQLExtractor:
    def extract_batch(self):
        # Implementation
        pass
```

### Adding Data Transformations

Create a new module `transformers/`:

```python
class DataTransformer:
    def clean_phone_numbers(self, df):
        # Implementation
        pass

    def standardize_dates(self, df):
        # Implementation
        pass
```

### Adding Data Validation

Create a validation module:

```python
class DataValidator:
    def validate_schema(self, df, expected_schema):
        # Implementation
        pass

    def check_nulls(self, df, required_columns):
        # Implementation
        pass
```
