# Enzyme Blockchain System

A complete blockchain implementation with **Proof of Authority and Association (PoA2)** consensus mechanism for industrial enzyme management and production.

## Features

### 🔗 Blockchain Core
- Immutable distributed ledger for enzyme production records
- Transaction-based architecture
- Cryptographic block hashing (SHA-256)
- Chain validation and integrity checks

### 🛡️ PoA2 Consensus Mechanism
- **Proof of Authority**: Only registered validators can create blocks
- **Association-based Reputation**: Validators gain reputation through successful validations
- **Reputation Decay**: Automatic reputation degradation over time
- **Association Network**: Validators form associations with peers for collaborative validation

### 🧬 Enzyme Smart Contracts
- Enzyme registration and lifecycle management
- Support for multiple enzyme types (Protease, Lipase, Amylase, Cellulase, Kinase, Ligase, Polymerase)
- Reaction tracking and optimization
- Production batch management
- Quality scoring and yield calculations
- Cost analysis and tracking

### 🏭 Industrial Features
- Multi-batch production workflows
- Temperature and pH monitoring
- Activity rate optimization
- Shelf-life tracking
- Quality assurance metrics

### 🎓 Local Training Environment
- Blockchain simulator for testing
- Synthetic enzyme production scenarios
- Reputation system validation
- Network behavior analysis

## Project Structure

```
blockchain/
├── src/
│   ├── core/
│   │   ├── block.py           # Block and Transaction classes
│   │   └── blockchain.py      # Main Blockchain implementation
│   ├── consensus/
│   │   └── poa2.py            # PoA2 consensus mechanism
│   ├── contracts/
│   │   └── enzyme.py          # Enzyme smart contracts
│   └── training.py            # Training simulator
├── tests/
│   └── test_blockchain.py     # Unit tests
├── main.py                    # Entry point
└── requirements.txt           # Dependencies
```

## Installation

1. **Clone the repository** or navigate to the project directory
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Run Training Simulation

```bash
python main.py
```

This will:
- Initialize 5 validator nodes
- Register 15 enzymes
- Run 10 batch production cycles
- Mine blocks to the blockchain
- Display summary statistics

### Run Tests

```bash
pytest tests/test_blockchain.py -v
```

## Usage Examples

### Create a Blockchain Instance

```python
from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus

# Create consensus and blockchain
consensus = PoA2Consensus(max_authorities=10)
blockchain = Blockchain(consensus)

# Register validators
consensus.register_authority("validator_1", "0x123...", "public_key_1")
```

### Register an Enzyme

```python
from src.contracts.enzyme import EnzymeContract, EnzymeType

contract = EnzymeContract()
contract.register_enzyme(
    enzyme_id="enz_001",
    enzyme_type=EnzymeType.PROTEASE,
    concentration=50.0,
    ph_optimum=7.0,
    temperature_optimum=37.0,
    activity_rate=100.0,
    shelf_life=365,
    cost=150.0,
    manufacturer="BioTech Labs",
    production_date="2024-01-01",
    expiration_date="2025-01-01"
)
```

### Create a Production Batch

```python
# Create batch
contract.create_batch(
    batch_id="batch_001",
    enzyme_ids=["enz_001", "enz_002"],
    target_product="Therapeutic_Protein"
)

# Record reactions
contract.create_reaction(
    reaction_id="rx_001",
    enzyme_id="enz_001",
    substrate="raw_protein",
    product="processed_protein"
)

# Complete reaction
contract.complete_reaction(
    reaction_id="rx_001",
    yield_percentage=87.5,
    yield_amount=75.0,
    cost=45.0,
    success=True
)
```

### Add to Blockchain

```python
# Add batch to blockchain as transaction
blockchain.add_transaction(
    sender="validator_1",
    recipient="enzyme_registry",
    amount=batch_cost,
    enzyme_data=batch_data
)

# Mine block
block = blockchain.mine_block("validator_1")
```

## API Reference

### Blockchain Methods
- `add_transaction(sender, recipient, amount, enzyme_data)` - Add pending transaction
- `mine_block(validator_id)` - Mine new block
- `validate_chain()` - Validate blockchain integrity
- `get_balance(address)` - Get address balance
- `get_chain_info()` - Get blockchain statistics

### PoA2 Consensus Methods
- `register_authority(node_id, address, public_key)` - Register validator
- `create_association(validator_a, validator_b, strength)` - Create association
- `validate_block(validator_id, block_hash, block_index)` - Check if validator can create blocks
- `update_reputation(validator_id, adjustment, reason)` - Update validator reputation
- `select_validator(block_index)` - Select next validator

### Enzyme Contract Methods
- `register_enzyme(...)` - Register new enzyme
- `update_enzyme_status(enzyme_id, status)` - Update enzyme status
- `create_reaction(...)` - Create reaction record
- `complete_reaction(...)` - Complete reaction with results
- `create_batch(...)` - Create production batch
- `get_batch_stats(batch_id)` - Get batch statistics

## Consensus Mechanism Details

### PoA2 Algorithm

1. **Authority Registration**: Validators register with the network and are assigned a reputation score (default: 100)

2. **Association Formation**: Validators can form associations with peers, creating a network of trust

3. **Block Validation**: When a block is validated:
   - Check validator is registered and active
   - Check reputation score >= 50
   - Calculate validator score = reputation + association bonuses
   - Award reputation for successful validation

4. **Reputation Decay**: All validators' reputation decays at regular intervals (default: 95% factor every hour)

5. **Validator Selection**: Next validator is selected based on highest composite score

## Industrial Applications

This blockchain system is designed for:

- **Pharmaceutical Manufacturing**: Track enzyme-based drug production
- **Biotechnology**: Manage enzyme inventories and reactions
- **Food Industry**: Monitor enzyme usage in food processing
- **Research**: Record and validate experimental results
- **Supply Chain**: Trace enzyme products from manufacture to use
- **Quality Assurance**: Maintain immutable records of production metrics

## Security Considerations

- **Immutability**: Once blocks are added, they cannot be modified
- **Validation**: PoA2 ensures only authorized validators create blocks
- **Reputation System**: Bad actors lose reputation and validation privileges
- **Cryptographic Hashing**: SHA-256 for block and transaction integrity
- **Chain Validation**: Regular checks ensure blockchain consistency

## Performance Metrics

- **Block Time**: Configurable (default: immediate with PoA2)
- **Throughput**: Limited by validator count and reaction complexity
- **Storage**: Linear with number of blocks and transactions
- **Scalability**: Can be extended with sharding or layer 2 solutions

## Future Enhancements

- [ ] REST API for remote access
- [ ] Web dashboard for monitoring
- [ ] Integration with IoT sensors
- [ ] Multi-chain interoperability
- [ ] Advanced analytics and reporting
- [ ] Machine learning for yield prediction
- [ ] Automated quality control contracts

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Contact

For questions or support, contact the development team.
