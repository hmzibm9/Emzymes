# Getting Started with the Enzyme Blockchain

## Overview

This guide will help you get started with the Enzyme Blockchain system. The system is designed to manage industrial enzyme production, track reactions, and maintain an immutable record of all production activities using a custom blockchain with PoA2 consensus.

## Prerequisites

- Python 3.10+
- pip (Python package manager)
- Basic understanding of blockchain concepts

## Installation

### 1. Navigate to the project directory

```bash
cd path/to/blockchain
```

### 2. Create and activate virtual environment (optional but recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the System

### Quick Start

To run a complete training simulation:

```bash
python main.py
```

This will:
- Create 5 validator nodes
- Register 15 different enzymes
- Simulate 10 production batches
- Mine blocks to the blockchain
- Display comprehensive statistics

### Output Example

```
BLOCKCHAIN STATUS:
  Chain Length: 11
  Valid: True
  Pending Transactions: 0

CONSENSUS NETWORK:
  Total Authorities: 5
  Active Authorities: 5
  Associations: 10
  Average Reputation: 100.00

ENZYME CONTRACT:
  Registered Enzymes: 15
  Total Reactions: 50
  Total Batches: 10
```

## Running Tests

Execute the test suite to verify the system:

```bash
pytest tests/test_blockchain.py -v
```

All tests should pass successfully.

## Basic Usage Examples

### Example 1: Create a Simple Blockchain

```python
from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus

# Initialize
consensus = PoA2Consensus(max_authorities=5)
blockchain = Blockchain(consensus)

# Register a validator
consensus.register_authority(
    node_id="validator_1",
    address="0x123456",
    public_key="pub_key_123"
)

# Add a transaction
blockchain.add_transaction(
    sender="alice",
    recipient="bob",
    amount=100.0
)

# Mine a block
block = blockchain.mine_block("validator_1")
print(f"Block #{block.index} mined: {block.hash()}")
```

### Example 2: Register and Track an Enzyme

```python
from src.contracts.enzyme import EnzymeContract, EnzymeType

contract = EnzymeContract()

# Register an enzyme
contract.register_enzyme(
    enzyme_id="PROTEASE_001",
    enzyme_type=EnzymeType.PROTEASE,
    concentration=50.0,
    ph_optimum=7.5,
    temperature_optimum=37.0,
    activity_rate=200.0,
    shelf_life=365,
    cost=250.0,
    manufacturer="BioTech Solutions",
    production_date="2024-01-01",
    expiration_date="2025-01-01"
)

# Get enzyme information
enzyme_info = contract.get_enzyme_info("PROTEASE_001")
print(f"Enzyme registered: {enzyme_info}")
```

### Example 3: Run a Production Reaction

```python
# Create a reaction
contract.create_reaction(
    reaction_id="RX_2024_001",
    enzyme_id="PROTEASE_001",
    substrate="raw_protein",
    product="processed_protein",
    temperature=37.0,
    ph=7.5
)

# Complete the reaction with results
contract.complete_reaction(
    reaction_id="RX_2024_001",
    yield_percentage=88.5,
    yield_amount=100.0,
    cost=50.0,
    success=True,
    notes="Optimal conditions maintained throughout"
)

print("Reaction recorded successfully")
```

### Example 4: Track Production Batches

```python
# Create a batch
contract.create_batch(
    batch_id="BATCH_2024_Q1",
    enzyme_ids=["PROTEASE_001", "LIPASE_001"],
    target_product="Therapeutic_Enzyme_Mix"
)

# Add reactions to batch
contract.add_reaction_to_batch("BATCH_2024_Q1", "RX_2024_001")
contract.add_reaction_to_batch("BATCH_2024_Q1", "RX_2024_002")

# Complete batch
contract.complete_batch("BATCH_2024_Q1", quality_score=92.5)

# Get batch statistics
stats = contract.get_batch_stats("BATCH_2024_Q1")
print(f"Batch Stats: {stats}")
```

### Example 5: Custom Simulation

```python
from src.training import BlockchainSimulator

# Create simulator with custom parameters
simulator = BlockchainSimulator(num_validators=10)

# Setup enzymes
simulator.setup_enzymes(num_enzymes=20)

# Run custom batches
for i in range(5):
    simulator.simulate_batch_production(
        batch_id=f"custom_batch_{i}",
        num_reactions=5
    )

# Export results
results = simulator.export_results()
print(results)
```

## Understanding PoA2 Consensus

### How PoA2 Works

1. **Authority Registration**: Validators register and receive initial reputation (100)
2. **Association Formation**: Validators form trust relationships
3. **Block Validation**: Validators with reputation ≥ 50 can create blocks
4. **Reputation Updates**: Successful validations increase reputation
5. **Decay Mechanism**: Reputation decreases over time if not maintained

### Validator Selection

The system selects the next validator based on:

```
Score = Reputation + (Association_Bonus × 10%)
```

Highest scoring validator gets selected.

## Project Structure

```
blockchain/
├── src/
│   ├── core/
│   │   ├── block.py              # Block/Transaction classes
│   │   ├── blockchain.py         # Main blockchain logic
│   │   └── __init__.py
│   ├── consensus/
│   │   ├── poa2.py              # PoA2 consensus
│   │   └── __init__.py
│   ├── contracts/
│   │   ├── enzyme.py            # Enzyme contracts
│   │   └── __init__.py
│   ├── training.py              # Training simulator
│   └── __init__.py
├── tests/
│   ├── test_blockchain.py       # Unit tests
│   └── __init__.py
├── main.py                      # Entry point
├── requirements.txt             # Dependencies
└── README.md                    # Project documentation
```

## Configuration

### Modifying Blockchain Parameters

In `src/core/blockchain.py`:

```python
class Blockchain:
    def __init__(self, consensus: Optional[PoA2Consensus] = None):
        self.mining_difficulty = 4  # Adjust difficulty
```

### Modifying PoA2 Parameters

In `src/consensus/poa2.py`:

```python
class PoA2Consensus:
    def __init__(self, max_authorities: int = 21):
        self.reputation_decay_factor = 0.95  # Decay rate
        self.reputation_decay_interval = 3600  # Interval in seconds
```

## Common Tasks

### Task 1: Add New Validator to Running System

```python
consensus.register_authority(
    node_id="validator_new",
    address="0xNewAddress",
    public_key="new_public_key"
)
```

### Task 2: Check Validator Status

```python
authority = consensus.authorities["validator_1"]
print(f"Reputation: {authority.reputation_score}")
print(f"Validations: {authority.validation_count}")
print(f"Associations: {len(authority.associations)}")
```

### Task 3: Penalize a Validator

```python
consensus.update_reputation("validator_1", -10.0, "failed_validation")
```

### Task 4: Export Blockchain Data

```python
import json

chain_data = {
    "blocks": [
        {
            "index": block.index,
            "hash": block.hash(),
            "validator": block.validator,
            "transactions": len(block.transactions)
        }
        for block in blockchain.chain
    ]
}

with open("blockchain_export.json", "w") as f:
    json.dump(chain_data, f, indent=2)
```

## Troubleshooting

### Issue: "No valid transactions to mine"

**Solution**: Ensure transactions are added before mining:
```python
blockchain.add_transaction("sender", "recipient", 100)
block = blockchain.mine_block("validator_1")
```

### Issue: Validator cannot create blocks

**Solution**: Check validator is registered and active:
```python
if validator_id in consensus.authorities:
    authority = consensus.authorities[validator_id]
    print(f"Status: {authority.is_active}, Reputation: {authority.reputation_score}")
```

### Issue: Chain validation fails

**Solution**: Check for block integrity:
```python
if blockchain.validate_chain():
    print("Blockchain is valid")
else:
    print("Blockchain has issues - check block hashes")
```

## Next Steps

1. **Explore the Code**: Review the source code in each module
2. **Run Examples**: Execute the example scripts provided
3. **Run Tests**: Verify all tests pass with `pytest`
4. **Extend Functionality**: Add custom validators or contracts
5. **Deploy**: Consider production deployment with proper security

## Resources

- [Blockchain Basics](https://en.wikipedia.org/wiki/Blockchain)
- [Proof of Authority](https://en.wikipedia.org/wiki/Proof_of_authority)
- [Smart Contracts](https://en.wikipedia.org/wiki/Smart_contract)

## Support

For issues or questions:
1. Check the README.md
2. Review test cases in `tests/test_blockchain.py`
3. Check simulation output for debugging

Happy coding! 🚀
