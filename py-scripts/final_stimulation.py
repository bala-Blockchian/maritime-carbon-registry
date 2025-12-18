import pandas as pd
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
import json

RPC_URL = "http://127.0.0.1:8545"
PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

with open("../maritime-carbon-registry/out/MaritimeCarbonRegistry.sol/MaritimeCarbonRegistry.json") as f:
    artifact = json.load(f)
    ABI = artifact["abi"]

w3 = Web3(Web3.HTTPProvider(RPC_URL))
account = Account.from_key(PRIVATE_KEY)
contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=ABI)

data = {
    'Vessel_Name': ['Arctic Star', 'Pacific Runner', 'Atlantic Giant', 'Indian Breeze', 'Gulf Trader'],
    'DWT': [80000, 50000, 120000, 75000, 45000],          
    'Distance_Sailed': [15000, 12000, 18000, 10000, 8000],
    'Fuel_Consumed': [1200, 950, 2800, 800, 700],         
}

# Arctic Star: CO2=3736, Grade=A, Timestamp=1766070385
# Pacific Runner: CO2=2958, Grade=C, Timestamp=1766070385
# Atlantic Giant: CO2=8719, Grade=C, Timestamp=1766070385
# Indian Breeze: CO2=2491, Grade=A, Timestamp=1766070385
# Gulf Trader: CO2=2179, Grade=E, Timestamp=1766070385

df = pd.DataFrame(data)

def run_calculations(dataframe):
    dataframe['CO2_Emissions'] = dataframe['Fuel_Consumed'] * 3.114
    dataframe['CII_Score'] = (dataframe['CO2_Emissions'] * 1_000_000) / (dataframe['DWT'] * dataframe['Distance_Sailed'])
    dataframe['Tax_Bill_EUR'] = dataframe['CO2_Emissions'] * 85

    def get_grade(score):
        if score < 3.5: return 'A'
        elif score < 5.0: return 'C'
        else: return 'E'

    dataframe['Grade'] = dataframe['CII_Score'].apply(get_grade)
    return dataframe

print("--- ORIGINAL FLEET DATA ---")
current_fleet = run_calculations(df)
print(current_fleet[['Vessel_Name', 'Grade', 'Tax_Bill_EUR']])

for idx, row in current_fleet.iterrows():
    vessel_name = row['Vessel_Name']
    co2 = int(row['CO2_Emissions'])
    grade = row['Grade']

    message_hash = w3.solidity_keccak(
        ["string", "uint256", "string"],
        [vessel_name, co2, grade]
    )
    eth_message = encode_defunct(message_hash)
    signed_message = Account.sign_message(eth_message, private_key=PRIVATE_KEY)
    signature = signed_message.signature

    nonce = w3.eth.get_transaction_count(account.address)
    tx = contract.functions.updateVesselGrade(vessel_name, co2, grade, signature).build_transaction({
        "from": account.address,
        "nonce": nonce,
        "gas": 300_000,
        "gasPrice": w3.to_wei("1", "gwei")
    })

    signed_tx = account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"{vessel_name} updated on-chain in block {receipt.blockNumber}")

print("\n--- ON-CHAIN VESSEL REPORTS ---")
for vessel in current_fleet['Vessel_Name']:
    report = contract.functions.getVesselReport(vessel).call()
    print(f"{vessel}: CO2={report[0]}, Grade={report[1]}, Timestamp={report[2]}")

print("\n--- OPTIMIZED FLEET (20% fuel reduction) ---")
sim_df = df.copy()
sim_df['Fuel_Consumed'] = sim_df['Fuel_Consumed'] * 0.80
optimized_fleet = run_calculations(sim_df)
print(optimized_fleet[['Vessel_Name', 'Grade', 'Tax_Bill_EUR']])
