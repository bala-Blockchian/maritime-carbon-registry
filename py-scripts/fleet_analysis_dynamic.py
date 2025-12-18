import asyncio
import websockets
import json
import pandas as pd
import sqlite3

API_KEY = "b1a30bacd53238f3c34023b9bf75e47398b48de4"

DB_NAME = "fleet_data.db"

def save_to_sqlite(df):
    """Saves the dataframe to a SQLite database file."""
    conn = sqlite3.connect(DB_NAME)
    df.to_sql('emissions_history', conn, if_exists='append', index=False)
    conn.close()

vessel_registry = {
    "ARCTIC STAR": {"DWT": 80000},
    "PACIFIC RUNNER": {"DWT": 50000}
}

def run_calculations(dataframe):
    dataframe['CO2_Emissions'] = dataframe['Fuel_Consumed'] * 3.114
    dataframe['CII_Score'] = (dataframe['CO2_Emissions'] * 1000000) / (dataframe['DWT'] * dataframe['Distance_Sailed'])
    dataframe['Tax_Bill_EUR'] = dataframe['CO2_Emissions'] * 85
    
    def get_grade(score):
        if score < 3.5: return 'A'
        elif score < 5.0: return 'C'
        else: return 'E'
        
    dataframe['Grade'] = dataframe['CII_Score'].apply(get_grade)
    dataframe['Timestamp'] = pd.Timestamp.now()
    return dataframe

async def stream_and_analyze():
    url = "wss://stream.aisstream.io/v0/stream"
    
    async with websockets.connect(url) as websocket:
        subscribe_msg = {
            "APIKey": API_KEY,
            "BoundingBoxes": [[[1.2, 103.6], [1.4, 104.0]]]
        }
        await websocket.send(json.dumps(subscribe_msg))
        print("--- LISTENING FOR LIVE SHIPS IN SINGAPORE ---")
        
    while True:
            message = await websocket.recv()
            data = json.loads(message)
            
            ship_name = data.get("MetaData", {}).get("ShipName", "Unknown").strip()
            speed = data.get("Message", {}).get("PositionReport", {}).get("Sog", 0)
            
            if speed < 0.5:
                continue

            dwt = vessel_registry.get(ship_name, {"DWT": 100000})["DWT"]
            
            df_live = pd.DataFrame({
                'Vessel_Name': [ship_name],
                'DWT': [dwt],
                'Distance_Sailed': [100],
                'Fuel_Consumed': [speed * 5.5]
            })
            
            results = run_calculations(df_live)
            save_to_sqlite(results)
            
            grade = results['Grade'].iloc[0]
            tax = results['Tax_Bill_EUR'].iloc[0]
            
            print(f"{ship_name:20} | Speed: {speed:>4}kts | Grade: [{grade}] | Carbon Tax: €{tax:,.0f}")

if __name__ == "__main__":
    try:
        asyncio.run(stream_and_analyze())
    except KeyboardInterrupt:
        print("\nStopping analysis...")