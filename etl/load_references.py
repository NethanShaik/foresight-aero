import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
import psycopg
from pandas.api.types import is_integer_dtype, is_numeric_dtype
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

class ETL_references:

    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent
        self.seeds = self.root / 'etl' / 'seeds'
        load_dotenv(dotenv_path=self.root / '.env')

    def extract(self):
        '''
        EXTRACT:
        In: references.csv
        Do: Extract
        Out: 1 dataframe
        '''
        file = {'references': self.seeds /'references.csv'}
        dataset = {}
        for name, path in file.items():
            if not path.exists():
                raise FileNotFoundError("File not found")
            dataset[name] = pd.read_csv(path)
        logger.info(f"Extracted {len(dataset)} files.")
        return dataset

    def transform(self, dataset):
        '''
        TRANSFORM:
        In: references.csv
        Do: Transform (check if all columns are present, and check to see if the cd is in the specified range and check for duplicates)
        Out: 1 dataframe
        '''
        df_references = dataset['references']
        columns_check = ['make','model','year','cd','frontal_area','source']
        for col in columns_check:
            if col not in df_references.columns:
                raise ValueError(f"Column {col} not found")
        required = ['make', 'model', 'year', 'cd', 'source']
        if df_references[required].isna().any().any():
            raise ValueError("Missing values in required columns")
        for row in df_references['cd']:
            if row > 0.1 and row < 0.6:
                continue
            else:
                raise ValueError(f"Row {row} not in correct range")
        if df_references.duplicated(subset=['make','model','year']).any():
            raise ValueError("Duplicate values in dataset")
        logger.info(f"Transformed: {df_references.shape}.")
        return df_references


    def load(self, data_transformed):
        '''
        LOAD:
        IN: df_references
        Do: create references_cars table if it doesnt exist, update and insert the rows
        Out: Dataset must be 16 rows x 6 columns
        Safe to re-run as the update and insert values updates existing rows instead of duplications
        '''
        column_data_types={}
        for col in data_transformed.columns:
            column_data_types[col]=data_transformed[col].dtypes
        for name, dtype in column_data_types.items():
            if is_integer_dtype(dtype):
                column_data_types[name]='INTEGER'
            elif  is_numeric_dtype(dtype):
                column_data_types[name]='DOUBLE PRECISION'
            else:
                column_data_types[name]='VARCHAR'

        with psycopg.connect(
            host="localhost",
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            port=5433
        ) as conn:
            with conn.cursor() as curr:
                columns_sql = ", ".join(f'"{col}" {dtype}' for col, dtype in column_data_types.items())
                curr.execute(f'create table if not exists references_cars({columns_sql}, PRIMARY KEY (make, model, year))')
                df = data_transformed.astype(object).where(data_transformed.notna(), None)
                cols = ", ".join(f'"{col}"' for col in df.columns)
                placeholders = ", ".join(["%s"] * len(df.columns))
                set_part = ", ".join(f'"{c}" = EXCLUDED."{c}"' for c in df.columns if c not in ["make","model","year"])
                rows = list(df.itertuples(index=False, name=None))
                query = f'insert into references_cars ({cols}) values ({placeholders}) on conflict (make, model, year) do update set {set_part}'
                curr.executemany(query,rows)
                logger.info(f'Inserted {len(rows)} rows')

if __name__ == '__main__':
    etl_references = ETL_references()
    data = etl_references.extract()

    data_transform = etl_references.transform(data)
    etl_references.load(data_transform)