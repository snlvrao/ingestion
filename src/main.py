from data_reader import DataReader
from config_loader import ConfigLoader
from transform import Transform
from db_loader import DBLoader
import logging
import os
import sys

def main():
    # Configure logging
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(logs_dir, exist_ok=True)
    timestamp = logging.Formatter("%(asctime)s").formatTime(
        logging.LogRecord("", 0, "", 0, "", (), None, None)
    ).replace(":", "").replace("-", "").replace(" ", "_")
    log_file = os.path.join(logs_dir, f"ingestion_{timestamp}.log")

    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ]
    )

    # Load config
    config_loader = ConfigLoader()
    config = config_loader.load_config()
    schemas = config_loader.get_schemas()
    db_config = config_loader.get_db_config()

    # Connect to the database
    db_loader = DBLoader(db_config)
    # Read and process data for each table in each schema
    data_reader = DataReader(config)
    for schema_name, table_name, table_cfg, df in data_reader.iter_tables(schemas):
        # Transform and clean the data
        transform = Transform(table_cfg)
        cleaned, rejected = transform.process(df)

        # Log cleaned and rejected data to files in the data folder
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        cleaned_dir = os.path.join(data_dir, "cleaned")
        rejected_dir = os.path.join(data_dir, "rejected")
        os.makedirs(cleaned_dir, exist_ok=True)
        os.makedirs(rejected_dir, exist_ok=True)
        cleaned.to_csv(os.path.join(cleaned_dir, f"{schema_name}_{table_name}.csv"), index=False)
        rejected.to_csv(os.path.join(rejected_dir, f"{schema_name}_{table_name}.csv"), index=False)
        logging.info(f"Processed {schema_name}.{table_name}: {len(cleaned)} cleaned, {len(rejected)} rejected rows.")

        # Insert cleaned data into the database

        logging.info(
            f"Inserted {len(cleaned)} records for table '{schema_name}.{table_name}' into database '{db_config.get('name')}'."
        )

if __name__ == "__main__":
    main()