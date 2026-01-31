import pandas as pd

file_path = r"d:\Learrning\MT5_Project\logs\news_history.csv"

try:
    print(f"Reading {file_path}...")
    df = pd.read_csv(file_path)
    
    # Sort
    # Convert to datetime for sorting
    # We combine Date and Time_UTC for accurate sorting
    df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time_UTC'])
    
    df_sorted = df.sort_values(by='Datetime')
    
    # Drop temp col
    df_sorted = df_sorted.drop(columns=['Datetime'])
    
    # Write back
    df_sorted.to_csv(file_path, index=False)
    print(f"Successfully sorted {len(df_sorted)} rows.")
    
    # Show last 5 rows
    print("\nLast 5 rows:")
    print(df_sorted.tail(5))
    
except Exception as e:
    print(f"Error: {e}")
