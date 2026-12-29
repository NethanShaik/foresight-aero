import json
import logging
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psycopg
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

class Vector:

    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent
        self.encoder = joblib.load(str(self.root / "ml" / "models"/ "encoder.joblib"))
        self.scaler = joblib.load(str(self.root / "ml" / "models"/ "scaler.joblib"))

        with open(self.root / "ml" / "models"/ "feature_list.json", "r") as file:
            self.feature_list = json.load(file)

        with open(self.root / "ml" / "models"/ "min_max_values.json", "r") as file:
            self.min_max_values = json.load(file)

        load_dotenv(self.root / ".env")

    def extract(self):
        with psycopg.connect(
            host="localhost",
            dbname=os.getenv("POSTGRES_DB"),
            user = os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            port=5433
        ) as conn, conn.cursor() as curr:
            curr.execute('select * from designs')
            columns = [col.name for col in curr.description]
            data = pd.DataFrame(curr.fetchall(), columns=columns)
            return data

    def transform(self, data):
        ids = data['design_id']
        categories = ['body_type', 'wheels_type']
        data_encoded = pd.DataFrame(self.encoder.transform(data[categories]), columns=self.encoder.get_feature_names_out())
        data_encoded = pd.concat([data.drop(columns=categories), data_encoded], axis=1)
        data_encoded = data_encoded[self.feature_list]
        data_scaled = self.scaler.transform(data_encoded)
        if data_scaled.shape[0] != 4165:
            raise ValueError(f" expected 4165 rows, got {data_scaled.shape[0]}")
        if data_scaled.shape[1] != 29:
            raise  ValueError(f"expected 29 columns, got {data_scaled.shape[1]}")
        if np.isnan(data_scaled).any():
            raise ValueError("Some values are null")
        return ids, data_scaled

    def load(self, ids, data_transformed):
        with psycopg.connect(
            host = 'localhost',
            dbname = os.getenv("POSTGRES_DB"),
            user = os.getenv("POSTGRES_USER"),
            password = os.getenv("POSTGRES_PASSWORD"),
            port = 5433
        ) as conn, conn.cursor() as curr:
            curr.execute('create extension if not exists vector')
            curr.execute('create table if not exists design_vectors (design_id VARCHAR PRIMARY KEY, embedding vector(29))')
            pair = [(design_id, str(vec.tolist())) for design_id, vec in zip(ids, data_transformed)]
            curr.executemany('insert into design_vectors (design_id, embedding) values (%s, %s::vector) on conflict (design_id) do update set embedding = EXCLUDED.embedding', pair)
            rows = len(pair)
            logger.info(f"inserted {rows}")


if __name__ == "__main__":
    vector = Vector()
    data = vector.extract()
    ids, data_transformed = vector.transform(data)
    vector.load(ids, data_transformed)