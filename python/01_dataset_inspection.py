import pandas as pd

def dataset_inspection(file_path):

    df = pd.read_csv(file_path)

    # Prints the number of rows and columns
    print(" -----the number of rows and columns-------")
    print("The rows and columns in the file are:", df.shape)
    print("                                     ")
    
    # Prints all column names
    print("--------All column names---------------")
    print("The names of the columns:", df.columns)
    print("                                      ")

    # Prints the data type of each column
    print("-------Data type of each column-------")
    print("The data types of each column:", df.dtypes)
    print("                                      ")

