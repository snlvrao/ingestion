from data_reader import DataReader
from config_loader import load_config

config = load_config()

def test_read_csv_file():
    data_reader = DataReader(config)
    result = data_reader.read_data()
    print(result)

