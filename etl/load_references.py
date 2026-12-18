import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
import psycopg
from pandas.api.types import is_integer_dtype, is_numeric_dtype


class ETL_references:
    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent
        self.seeds = self.root / 'etl' / 'seeds'
        load_dotenv(dotenv_path=self.root / '.env')

    def extract(self):
        file = {'references': self.seeds /'references.csv'}
        dataset = {}
        for name, path in file.items():
            if not path.exists():
                raise FileNotFoundError(f"File not found")
            dataset[name] = pd.read_csv(path)
        return dataset

    def transform(self, dataset):
        df_references = dataset['references']
        columns_check = ['make','model','year','cd','frontal_area','source']
        for col in df_references.columns:
            if col not in columns_check:
                raise ValueError(f"Column {col} not found")
        for row in df_references['cd']:
            if row > 0.1 and row < 0.6:
                continue
            else:
                raise ValueError(f"Row {row} not in correct range")
        if df_references.duplicated(subset=['make','model','year']).any():
            raise ValueError(f"Duplicate values in dataset")
        return df_references
    def load(self, data_transformed):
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
                print(query)
                curr.executemany(query,rows)
                print(f'Inserted {len(rows)} rows')

if __name__ == '__main__':
    etl_references = ETL_references()
    data = etl_references.extract()
    for name, df in data.items():
        print(name, df.shape)
    data_transform = etl_references.transform(data)
    load_data = etl_references.load(data_transform)
    print(load_data)