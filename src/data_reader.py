import pandas as pd
from typing import Any, List, Dict
import logging

class DataReader:
    """
    Utilities for reading data from local files into pandas DataFrames.
    """
    def __init__(self, config, logger=None):
        self.config = config
        self.logger = logger or logging.getLogger(self.__class__.__name__)

    def read_table(self, table_cfg: Dict[str, Any]) -> pd.DataFrame:
        """
        Read data for a table config dict and return a DataFrame.
        """
        file_name = table_cfg["file_name"]
        file_type = table_cfg["file_type"]
        file_path = table_cfg["file_path"]
        self.logger.info(f"Reading file '{file_name}' from path: {file_path}")

        try:
            if file_type == "json":
                df = pd.read_json(file_path)
            elif file_type == "csv":
                df = pd.read_csv(file_path)
            else:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                df = pd.DataFrame(lines, columns=["line"])
            self.logger.info(f"File '{file_name}': Loaded {len(df)} rows.")
        except Exception as e:
            self.logger.error(f"Failed to read file '{file_name}': {e}")
            raise
        return df

    def iter_tables(self, schemas: List[Dict[str, Any]]):
        """
        Generator that yields (schema_name, table_name, table_cfg, DataFrame) for each table in each schema.
        """
        for schema in schemas:
            schema_name = schema.get("schema_name")
            for table_cfg in schema.get("tables", []):
                table_name = table_cfg.get("table_name")
                df = self.read_table(table_cfg)
                yield schema_name, table_name, table_cfg, df