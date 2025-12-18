from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
import json

RPC_URL = "http://127.0.0.1:8545" 
PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

VESSEL_NAME = "Chennai Express"
CO2_EMISSIONS = 3114
GRADE = "B"

with open("../maritime-carbon-registry/out/MaritimeCarbonRegistry.sol/MaritimeCarbonRegistry.json") as f:
    artifact = json.load(f)
    ABI = artifact["abi"]

w3 = Web3(Web3.HTTPProvider(RPC_URL))
account = Account.from_key(PRIVATE_KEY)

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=ABI
)

message_hash = w3.solidity_keccak(
    ["string", "uint256", "string"],
    [VESSEL_NAME, CO2_EMISSIONS, GRADE]
)
print("Message Hash:", message_hash.hex())
eth_signed_message = encode_defunct(message_hash)
signed_message = Account.sign_message(
    eth_signed_message,
    private_key=PRIVATE_KEY
)
signature = signed_message.signature
print("Signature:", signature.hex())

nonce = w3.eth.get_transaction_count(account.address)

tx = contract.functions.updateVesselGrade(
    VESSEL_NAME,
    CO2_EMISSIONS,
    GRADE,
    signature
).build_transaction({
    "from": account.address,
    "nonce": nonce,
    "gas": 300_000,
    "gasPrice": w3.to_wei("1", "gwei")
})

signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)


print("Transaction sent:", tx_hash.hex())
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
print("Transaction mined in block:", receipt.blockNumber)

report = contract.functions.getVesselReport(VESSEL_NAME).call()

print("\n--- Vessel Report ---")
print("CO2 Emissions:", report[0])
print("Grade:", report[1])
print("Timestamp:", report[2])
