from dotenv import load_dotenv
from pathlib import Path
import pandas as pd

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

        return datasets

    def transform(self):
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
        pass

    def load(self):
        '''
             LOAD:
                IN: The final merge dataset
                Do: create design table if it doesnt exist, update and insert the rows
                Out: Dataset must be 4165 rows × 37 columns
                Safe to re-run as the update and insert values updates existing rows instead od duplications

            '''
        pass


if __name__ == "__main__":
    etl = ETL()
    data = etl.extract()
    for name, df in data.items():
        print(name, df.shape)