import numpy as np
import pandas as pd
import re
import logging

class Transform:
    """
    Utilities for transforming and cleaning pandas DataFrames based on schema definitions.
    """
    def __init__(self, config, logger=None):
        self.config = config
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        
    def process(self, dataframe):
        required_columns = [
            col['name'] for col in self.config.get('columns', []) if col.get('required', False)
        ]
        # Build a mapping from column name to its config info for quick lookup
        col_info = {col['name']: col for col in self.config.get('columns', [])}
        cleaned_mask = pd.Series(True, index=dataframe.index)
        for column in dataframe.columns:
            pattern = col_info.get(column, {}).get('pattern')
            is_required = column in required_columns

            # Strip whitespace for string columns
            if col_info.get(column, {}).get('type') == 'str':
                dataframe[column] = dataframe[column].astype(str).str.strip()

            if is_required:
                # If required column is missing or NaN, mark as rejected
                cleaned_mask &= dataframe[column].notna()
                if pattern:
                    regex = re.compile(pattern)
                    match_mask = dataframe[column].apply(lambda x: bool(regex.fullmatch(str(x))))
                    cleaned_mask &= match_mask
                    
        cleaned = dataframe[cleaned_mask].reset_index(drop=True)
        rejected = dataframe[~cleaned_mask].reset_index(drop=True)
        return cleaned, rejected