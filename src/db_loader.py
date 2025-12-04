import logging
import psycopg

class DBLoader:
    """
    Simple utility class for loading DataFrames into PostgreSQL using psycopg3.
    """
    def __init__(self, db_config, logger=None):
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        self.db_config = db_config

        self.conn = None
        self._connect()

    def _connect(self):
        """Create a psycopg connection to PostgreSQL."""
        try:
            self.logger.info("Connecting to PostgreSQL database...")
            self.conn = psycopg.connect(
                host=self.db_config["host"],
                port=self.db_config["port"],
                dbname=self.db_config["name"],
                user=self.db_config["user"],
                password=self.db_config["password"],
            )
            self.logger.info(f"Connected to {self.db_config['name']}.")
        except Exception as e:
            self.logger.error(f"Failed to connect to {self.db_config['name']}: {e}")
            raise

    def close(self):
        if self.conn:
            self.conn.close()
            self.logger.info("Database connection closed.")
