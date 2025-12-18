
# Maritime Carbon Registry - Fleet CII & Carbon Tax Simulation

## Overview

This project demonstrates how to track and manage vessel carbon emissions on-chain using Solidity and Python. It includes:

1. **A Solidity smart contract** to store vessel CO₂ emissions, CII grade, and timestamp.
2. **A Python script** to calculate vessel carbon data, generate signatures, and interact with the smart contract.

The goal is to simulate fleet carbon compliance and demonstrate integration between off-chain calculations and on-chain storage.

---

## Smart Contract: `MaritimeCarbonRegistry`

The Solidity contract is responsible for:

* Storing vessel reports (`CO2 Emissions`, `CII Grade`, `Timestamp`) using a mapping.
* Updating vessel reports via `updateVesselGrade`, only when called with a valid **owner signature**.
* Verifying signatures with `verifySignature` to ensure only authorized reporters can update data.
* Retrieving reports with `getVesselReport`.

Key points:

* Uses `ECDSA` and `MessageHashUtils` to verify signatures.
* Each vessel report includes CO₂ emissions, grade (A–E), and the block timestamp.
* Only the contract owner can authorize updates via cryptographic signatures.

---

## Python Script: `call_registry.py`

The Python script does the following:

1. **Fleet Data Setup**

   * Creates a DataFrame with vessel names, DWT, distance sailed, and fuel consumed.
   * Calculates CO₂ emissions, CII score, carbon tax (in Euros), and assigns a grade (A–E).

2. **Web3 Setup**

   * Connects to a local Ethereum node (Anvil) using Web3.py.
   * Loads the contract ABI from the raw JSON output of Foundry.
   * Sets up the account using a private key.

3. **Message Signing and Contract Calls**

   * For each vessel, generates a Solidity-compatible message hash using `abi.encodePacked`.
   * Signs the message with the owner’s private key (EIP-191 standard).
   * Sends a transaction calling `updateVesselGrade` with the vessel name, CO₂, grade, and signature.
   * Waits for transaction receipt to confirm the report is stored on-chain.

4. **Data Retrieval**

   * Reads back the stored reports using `getVesselReport` and prints them.

5. **Optimization Simulation**

   * Simulates a 20% fuel reduction for each vessel.
   * Recalculates CO₂, CII grade, and carbon tax to show potential environmental and financial improvements.

---

## How to Run

1. **Install dependencies**

```bash
python3 -m pip install web3 eth-account pandas
```

2. **Start a local Ethereum node (Anvil)**

```bash
anvil
```

3. **Deploy the contract** using Foundry:

```bash
forge script script/Deploy.s.sol --fork-url http://127.0.0.1:8545 --broadcast
```

4. **Update the Python script** with your contract address and private key.

5. **Run the script**:

```bash
python3 call_registry.py
```

6. **Check output**

   * Original fleet data with grades and taxes
   * On-chain stored reports
   * Optimized fleet simulation results

---

## Key Concepts Demonstrated

* Solidity smart contract for storing structured data
* Off-chain calculation of carbon emissions and CII grades
* ECDSA signature verification for authorized updates
* Python-Web3 integration for sending transactions and reading contract state
* Simulation of fuel savings and cost reduction
