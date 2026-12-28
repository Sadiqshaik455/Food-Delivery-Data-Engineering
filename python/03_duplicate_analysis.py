
import pandas as pd
from pathlib import Path


# ==========================================
# STEP 1: PROJECT FOLDER PATHS
# ==========================================

PROJECT_DIR = Path(
    r"C:\Users\SADIQ SHAIK\OneDrive\Desktop\Data Analyst Projects\Food-Delivery-Data-Engineering"
)

REPORT_DIR = PROJECT_DIR / "reports"

OUTPUT_FILE = REPORT_DIR / "duplicate_analysis_report.xlsx"

# Create reports folder if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# STEP 2: CREATE EMPTY LISTS
# ==========================================

summary = []

complete_duplicates = []

key_analysis = []

inconsistencies = []


# ==========================================
# STEP 3: FIND ALL CSV FILES
# ==========================================

csv_files = []

for file in PROJECT_DIR.rglob("*.csv"):

    # Ignore CSV files inside reports and Git folders
    if "reports" in file.parts:
        continue

    if ".git" in file.parts:
        continue

    csv_files.append(file)


print("Project folder:", PROJECT_DIR)

print("Total CSV files found:", len(csv_files))


# Stop if no CSV files are found
if len(csv_files) == 0:

    raise FileNotFoundError(
        "No CSV files found. Please check your dataset location."
    )


# ==========================================
# STEP 4: ANALYSE EACH CSV FILE
# ==========================================

for file in csv_files:

    print("\nAnalysing:", file.name)

    # Read CSV file
    df = pd.read_csv(file, low_memory=False)

    # Count total rows and columns
    total_rows = len(df)

    total_columns = len(df.columns)


    # ======================================
    # STEP 5: COMPLETE ROW DUPLICATES
    # ======================================

    duplicate_count = df.duplicated().sum()

    duplicate_rows = df[
        df.duplicated(keep=False)
    ].copy()

    if len(duplicate_rows) > 0:

        duplicate_rows.insert(
            0,
            "File_Name",
            file.name
        )

        complete_duplicates.append(duplicate_rows)


    # ======================================
    # STEP 6: PRIMARY KEY DUPLICATE ANALYSIS
    # ======================================

    key_columns = []

    # Check whether id column exists
    if "id" in df.columns:

        key_columns.append("id")

    # Check order_number in orders.csv
    if file.name.lower() == "orders.csv":

        if "order_number" in df.columns:

            key_columns.append("order_number")


    for key_column in key_columns:

        # Find repeated non-empty key values
        repeated_keys = df[
            df[key_column].notna()
            &
            df[key_column].duplicated(keep=False)
        ]

        # Group records having the same key
        for key_value, group in repeated_keys.groupby(key_column):

            different_columns = []

            # Check other columns for conflicting values
            for column in df.columns:

                if column != key_column:

                    if group[column].nunique(dropna=True) > 1:

                        different_columns.append(column)


            # Save key analysis
            key_analysis.append({

                "File_Name": file.name,

                "Key_Column": key_column,

                "Key_Value": key_value,

                "Occurrences": len(group),

                "Conflicting_Columns": ", ".join(
                    different_columns
                )

            })


            # ==================================
            # STEP 7: IDENTIFY INCONSISTENCIES
            # ==================================

            for column in different_columns:

                inconsistencies.append({

                    "File_Name": file.name,

                    "Column_Name": column,

                    "Issue": (
                        f"Repeated {key_column} "
                        f"{key_value} has different values"
                    ),

                    "Possible_Cause": (
                        "Conflicting or incorrect records"
                    ),

                    "Action_Required": (
                        "Inspect the original records"
                    )

                })


    # ======================================
    # STEP 8: SAVE SUMMARY INFORMATION
    # ======================================

    summary.append({

        "File_Name": file.name,

        "Total_Rows": total_rows,

        "Total_Columns": total_columns,

        "Duplicate_Rows": int(duplicate_count),

        "Unique_Rows_After_Exact_Deduplication": (
            total_rows - int(duplicate_count)
        )

    })


# ==========================================
# STEP 9: CONVERT LISTS INTO DATAFRAMES
# ==========================================

summary_df = pd.DataFrame(summary)


if complete_duplicates:

    complete_duplicates_df = pd.concat(
        complete_duplicates,
        ignore_index=True
    )

else:

    complete_duplicates_df = pd.DataFrame()


key_analysis_df = pd.DataFrame(

    key_analysis,

    columns=[
        "File_Name",
        "Key_Column",
        "Key_Value",
        "Occurrences",
        "Conflicting_Columns"
    ]

)


inconsistencies_df = pd.DataFrame(

    inconsistencies,

    columns=[
        "File_Name",
        "Column_Name",
        "Issue",
        "Possible_Cause",
        "Action_Required"
    ]

)


# ==========================================
# STEP 10: EXPORT RESULTS TO EXCEL
# ==========================================

try:

    if OUTPUT_FILE.exists():

        # Update existing workbook
        # Preserve sheets not created by this script

        with pd.ExcelWriter(

            OUTPUT_FILE,

            engine="openpyxl",

            mode="a",

            if_sheet_exists="replace"

        ) as writer:

            summary_df.to_excel(
                writer,
                sheet_name="Duplicate_Summary",
                index=False
            )

            complete_duplicates_df.to_excel(
                writer,
                sheet_name="Complete_Row_Duplicates",
                index=False
            )

            key_analysis_df.to_excel(
                writer,
                sheet_name="Duplicate_Key_Analysis",
                index=False
            )

            inconsistencies_df.to_excel(
                writer,
                sheet_name="Duplicate_Inconsistencies",
                index=False
            )

    else:

        # Create a new workbook

        with pd.ExcelWriter(

            OUTPUT_FILE,

            engine="openpyxl"

        ) as writer:

            summary_df.to_excel(
                writer,
                sheet_name="Duplicate_Summary",
                index=False
            )

            complete_duplicates_df.to_excel(
                writer,
                sheet_name="Complete_Row_Duplicates",
                index=False
            )

            key_analysis_df.to_excel(
                writer,
                sheet_name="Duplicate_Key_Analysis",
                index=False
            )

            inconsistencies_df.to_excel(
                writer,
                sheet_name="Duplicate_Inconsistencies",
                index=False
            )


    # ======================================
    # STEP 11: DISPLAY FINAL RESULTS
    # ======================================

    print("\n" + "=" * 45)

    print("DUPLICATE ANALYSIS COMPLETED SUCCESSFULLY")

    print("=" * 45)

    print("Total CSV files analysed:", len(csv_files))

    print("Total duplicate records:", int(
        summary_df["Duplicate_Rows"].sum()
    ))

    print("Excel report saved at:")

    print(OUTPUT_FILE)

    print("\nOriginal CSV files were not modified.")


except PermissionError:

    print("\nERROR: Excel file is currently locked.")

    print("Please close the Excel workbook and run again.")

    print("File:", OUTPUT_FILE)


