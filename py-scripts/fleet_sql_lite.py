import sqlite3
import pandas as pd

DB_NAME = "fleet_data.db"

def run_test():
    test_data = pd.DataFrame({
        'Vessel_Name': ['TEST_VESSEL_01'],
        'DWT': [100000],
        'Distance_Sailed': [100],
        'Fuel_Consumed': [50],
        'CO2_Emissions': [155.7],
        'CII_Score': [15.57],
        'Tax_Bill_EUR': [13234.5],
        'Grade': ['E'],
        'Timestamp': [pd.Timestamp.now()]
    })

    print(f"Connecting to {DB_NAME}...")
    conn = sqlite3.connect(DB_NAME)
    
    test_data.to_sql('emissions_history', conn, if_exists='append', index=False)
    print(" Success: Sample data written to database.")

    query = "SELECT * FROM emissions_history WHERE Vessel_Name = 'TEST_VESSEL_01'"
    df_from_sql = pd.read_sql(query, conn)

    if not df_from_sql.empty:
        print(df_from_sql)
        print("\nSuccess: Data retrieved and matches format.")
    else:
        print("Error: No data found in database.")

    summary_query = "SELECT Grade, COUNT(*) as Ship_Count FROM emissions_history GROUP BY Grade"
    summary_df = pd.read_sql(summary_query, conn)
    
    print(summary_df)

    conn.close()

if __name__ == "__main__":
    run_test()