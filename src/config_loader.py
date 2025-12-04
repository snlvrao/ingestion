import yaml
import os
import logging

class ConfigLoader:
    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        self.config = None

    def load_config(self):
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "sources.yml",
        )
        self.logger.info(f"Loading config...")
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
            self.logger.info("Config loaded successfully.")
            return self.config
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            raise

    def get_schemas(self):
        if self.config is None:
            self.config = self.load_config()
        schemas = self.config.get("schemas", [])
        if not schemas:
            self.logger.error("No schemas defined in config file.")
            raise ValueError("No schemas defined in config file.")
        return schemas

    def get_db_config(self):
        if self.config is None:
            self.config = self.load_config()
        db_config = self.config.get("database", {})
        if not db_config:
            self.logger.error("No database configuration defined in config file.")
            raise ValueError("No database configuration defined in config file.")
        return db_config