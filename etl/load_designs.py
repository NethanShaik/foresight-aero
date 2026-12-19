from dotenv import load_dotenv
from pathlib import Path
import pandas as pd
import psycopg
import os
from pandas.api.types import is_bool_dtype, is_numeric_dtype
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

class ETL:

    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent
        self.raw_dir = self.root / "data" / "raw"
        self.interim_dir = self.root / "data" / "interim"
        load_dotenv(dotenv_path=self.root / ".env")

    def extract(self):
        '''
            EXTRACT
                In: DrivAerNet_ParametricData.csv, DrivAerNetPlusPlus_CarDesign_Areas.csv, DrivAerNetPlusPlus_Cd_8k_Updated.csv, splits.csv
                Do: Extract
                Out: 4 dataframes
                Fail if: dataset does not exist
            '''
        files = {
            "parametric": self.raw_dir / "DrivAerNet_ParametricData.csv",
            "areas": self.raw_dir / "DrivAerNetPlusPlus_CarDesign_Areas.csv",
            "drag": self.raw_dir / "DrivAerNetPlusPlus_Cd_8k_Updated.csv",
            "splits": self.interim_dir / "splits.csv"
        }
        datasets = {}
        for name, path in files.items():
            if not path.exists():
                raise FileNotFoundError(f"Missing File: {path}")
            datasets[name] = pd.read_csv(path)

        logger.info(f"Extracted {len(datasets)} files.")
        return datasets

    def transform(self, datasets):
        '''
            TRANSFORM:
                In: DrivAerNet_ParametricData.csv, DrivAerNetPlusPlus_CarDesign_Areas.csv, DrivAerNetPlusPlus_Cd_8k_Updated.csv and splits.csv from extract
                Do: Rename
                    ParametricData = ParametricData.rename(columns={"Experiment": "design_id"})
                    CarDesign_Areas = CarDesign_Areas.rename(columns={"Car Design": "design_id"})
                    Drag_Values = Drag_Values.rename(columns={"ID": "design_id"})
                    Underbody+_type = smooth from the design_id
                    Left Merge Parametric Data with Drag_Values and CarDesign on design_id
                    Drop Average_CD as it is identical to drag values
                    from design id, extract body type (Estateback, notchback, fastback) and make new column body_type
                    from desgin id extract wheel type ("WWC": "Wheels_Closed", "WWS": "Wheels_Open_Smooth", "WW": "Wheels_Open_Detailed") made new column wheels_type
                    from design id extract has mirrors and create column has_mirrors
                    use the split.csv to identify which rows goes for training, validation and testing
                    ensure each column has the correct data type (numbers, boolean, char)
                   Output: single dataset with 4165 rows × 37 columns (excluding split)

             Fail if: any of the above condition fails, row and column mismatch in count, target column is missing, no labels allocated to identify which split, duplicate design_id
            '''
        parametric = datasets['parametric']
        areas = datasets['areas']
        drag = datasets['drag']
        splits = datasets['splits']

        parametric = parametric.rename(columns={'Experiment':'design_id'})
        areas = areas.rename(columns={'Car Design':'design_id'})
        drag = drag.rename(columns={'ID':'design_id'})

        first_merge = parametric.merge(areas, on='design_id', how='left', validate='one_to_one')
        second_merge = first_merge.merge(drag, on='design_id', how='left', validate='one_to_one')
        final_merge = second_merge.merge(splits, on='design_id', how='left', validate='one_to_one')
        final_merge = final_merge.drop('Average Cd', axis=1)

        body_type_id = final_merge['design_id'].str.split('_').str[0]
        final_merge['body_type'] = ['Estateback' if x == 'E' else 'Fastback' if x == 'F' else 'Notchback' for x in body_type_id]

        underbody_type_id = final_merge['design_id'].str.split('_').str[1]
        final_merge['underbody_type'] = underbody_type_id

        final_merge['wheels_type'] = final_merge['design_id'].str.extract(r"_(WWC|WWS|WW)_", expand=False)

        final_merge['has_mirrors'] = final_merge['design_id'].str.contains("_WM")

        required = ['design_id', "Drag_Value", "split", "body_type", "wheels_type", "has_mirrors", "underbody_type"]

        columns_length = len(final_merge.columns)
        row_length = len(final_merge)

        if columns_length != 38 or row_length != 4165:
            raise ValueError(f"Final Dataframe shape count is a mismatch to target, got {final_merge.shape}")
        missing = [col for col in required if col not in final_merge.columns]
        if missing:
            raise ValueError(f"Missing Columns: {missing}")
        if final_merge['design_id'].duplicated().any():
            raise ValueError("Duplicate Value Present")
        if final_merge['Drag_Value'].isna().any():
            raise ValueError("Drag Value missing for some rows")
        if final_merge['split'].isna().any():
            raise ValueError("split values missing")

        logger.info(f"Transformed: {final_merge.shape}.")
        return final_merge

    def load(self, data_transformed):
        '''
             LOAD:
                IN: The final merge dataset
                Do: create design table if it doesn't exist, update and insert the rows
                Out: Dataset must be 4165 rows × 38 columns
                Safe to re-run as the update and insert values updates existing rows instead of duplications

            '''
        column_data_type = {}
        for col in data_transformed.columns:
            column_data_type[col] = data_transformed[col].dtypes
        for col, data_type in column_data_type.items():
            if is_bool_dtype(data_type):
                column_data_type[col] = "BOOLEAN"
            elif is_numeric_dtype(data_type):
                column_data_type[col] = "DOUBLE PRECISION"
            else:
                column_data_type[col] = "VARCHAR"

        with psycopg.connect(
                host="localhost",
                port=5433,
                dbname=os.getenv("POSTGRES_DB"),
                user=os.getenv("POSTGRES_USER"),
                password=os.getenv("POSTGRES_PASSWORD"),
        ) as conn:
            with conn.cursor() as curr:
                columns_sql = ", ".join(f'"{col}" {dtype}  PRIMARY KEY' if col == 'design_id' else f'"{col}" {dtype}' for col, dtype in column_data_type.items())
                curr.execute(f'Create table if not exists designs({columns_sql})')
                df = data_transformed.astype(object).where(data_transformed.notna(), None)
                cols = ", ".join(f'"{c}"' for c in df.columns)
                placeholders = ", ".join(["%s"] * len(df.columns))
                set_part = ", ".join(f'"{c}" = EXCLUDED."{c}"' for c in df.columns if c != "design_id")
                rows  = list(df.itertuples(index=False,name=None))
                query = f'insert into designs ({cols}) values ({placeholders}) on conflict (design_id) do update set {set_part}'

                curr.executemany(query,rows)
                logger.info(f"Inserted {len(rows)} rows")

if __name__ == "__main__":
    etl = ETL()
    data = etl.extract()
    data_transform = etl.transform(data)
    etl.load(data_transform)