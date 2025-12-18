import pandas as pd

data = {
    'Vessel_Name': ['Arctic Star', 'Pacific Runner', 'Atlantic Giant', 'Indian Breeze', 'Gulf Trader'],
    'DWT': [80000, 50000, 120000, 75000, 45000],          
    'Distance_Sailed': [15000, 12000, 18000, 10000, 8000],
    'Fuel_Consumed': [1200, 950, 2800, 800, 700],         
}

df = pd.DataFrame(data)

def run_calculations(dataframe):
    # Calculate CO2 (Fuel used * 3.114)
    dataframe['CO2_Emissions'] = dataframe['Fuel_Consumed'] * 3.114
    
    # Calculate CII Score (Efficiency)
    # Formula: (Grams of CO2) / (Size * Distance)
    dataframe['CII_Score'] = (dataframe['CO2_Emissions'] * 1000000) / (dataframe['DWT'] * dataframe['Distance_Sailed'])
    
    # Calculate the Carbon Tax (Total CO2 * 85 Euros)
    dataframe['Tax_Bill_EUR'] = dataframe['CO2_Emissions'] * 85
    
    # Give it a Grade (A to E)
    def get_grade(score):
        if score < 3.5: return 'A'
        elif score < 5.0: return 'C'
        else: return 'E'
        
    dataframe['Grade'] = dataframe['CII_Score'].apply(get_grade)
    return dataframe

print("--- ORIGINAL FLEET DATA ---")
current_fleet = run_calculations(df)
print(current_fleet[['Vessel_Name', 'Grade', 'Tax_Bill_EUR']])

print("\n--- OPTIMIZED FLEET (Slowing down saves 20% fuel) ---")
sim_df = df.copy() 
sim_df['Fuel_Consumed'] = sim_df['Fuel_Consumed'] * 0.80 # 20% fuel reduction
optimized_fleet = run_calculations(sim_df)
print(optimized_fleet[['Vessel_Name', 'Grade', 'Tax_Bill_EUR']])