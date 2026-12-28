import pandas as pd

#This function gives missing values and percentage.
def data_quality_analysis(file_path):
    df=pd.read_csv(file_path)
    total_rows = len(df)
    print(f"rows in that file are:{df.shape[0]}")

    # Inspect every column
    for column in df.columns:
        missing_count = df[column].isnull().sum()
        missing_percentage = (
            (missing_count / total_rows) * 100
            if total_rows > 0 else 0
        )
        #This program helps to get the columns where there is missing count.
        if missing_count > 0:
            print(
                f"{column}: "
                f"{missing_count} missing values "
                f"({missing_percentage:.2f}%)"
            )

