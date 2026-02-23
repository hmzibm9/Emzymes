# Extension Guide - Building on the Enzyme Blockchain

This guide shows how to extend the Enzyme Blockchain system with custom features.

## Extension Points

### 1. Adding Custom Enzyme Types

**File**: `src/contracts/enzyme.py`

```python
from enum import Enum

# Add to EnzymeType enum
class EnzymeType(Enum):
    # Existing types...
    PROTEASE = "protease"
    LIPASE = "lipase"
    
    # NEW CUSTOM TYPES
    CUSTOM_ENZYME_1 = "custom_enzyme_1"
    CUSTOM_ENZYME_2 = "custom_enzyme_2"
    NUCLEASE = "nuclease"
    TRANSFERASE = "transferase"
```

Usage:
```python
contract.register_enzyme(
    enzyme_id="enz_custom_001",
    enzyme_type=EnzymeType.CUSTOM_ENZYME_1,
    # ... other parameters
)
```

### 2. Adding Custom Validators

**File**: `src/consensus/poa2.py`

```python
class CustomValidator:
    """Extended validator with additional properties"""
    
    def __init__(self, base_authority):
        self.authority = base_authority
        self.department = None
        self.specialization = None
        self.max_concurrent_validations = 5
    
    def set_specialization(self, specialization):
        self.specialization = specialization
        return self

# Register with custom properties
consensus = PoA2Consensus()
consensus.register_authority("v1", "0x123", "pk1")

# Extend with custom validator
custom_v1 = CustomValidator(consensus.authorities["v1"])
custom_v1.set_specialization("protease_reactions")
```

### 3. Custom Consensus Rules

**Create file**: `src/consensus/custom_rules.py`

```python
from src.consensus.poa2 import PoA2Consensus

class CustomPoA2Consensus(PoA2Consensus):
    """Extended PoA2 with custom validation rules"""
    
    def __init__(self):
        super().__init__()
        self.max_transactions_per_block = 100
        self.min_validator_uptime = 0.9  # 90%
    
    def validate_block(self, validator_id, block_hash, block_index):
        """Override with custom rules"""
        
        # Call parent validation
        can_validate, msg = super().validate_block(validator_id, block_hash, block_index)
        if not can_validate:
            return False, msg
        
        # Add custom rules
        authority = self.authorities[validator_id]
        
        # Check uptime
        if hasattr(authority, 'uptime') and authority.uptime < self.min_validator_uptime:
            return False, "Validator uptime too low"
        
        # Check consecutive validations
        if hasattr(authority, 'consecutive_validations') and \
           authority.consecutive_validations >= 3:
            return False, "Max consecutive validations reached"
        
        return True, "Custom validation passed"
    
    def select_validator(self, block_index):
        """Custom validator selection"""
        # Implement custom selection logic
        return super().select_validator(block_index)
```

### 4. Custom Smart Contracts

**Create file**: `src/contracts/production.py`

```python
from src.contracts.enzyme import EnzymeContract
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class ProductionMetrics:
    """Custom production metrics"""
    uptime: float
    error_rate: float
    efficiency: float
    cost_per_unit: float

class ProductionContract(EnzymeContract):
    """Extended enzyme contract with production metrics"""
    
    def __init__(self):
        super().__init__()
        self.production_metrics: Dict[str, ProductionMetrics] = {}
    
    def record_metrics(self, facility_id: str, metrics: ProductionMetrics):
        """Record production metrics"""
        self.production_metrics[facility_id] = metrics
        self._record_transaction("metrics_recorded", facility_id)
    
    def get_facility_efficiency(self, facility_id: str) -> float:
        """Get facility efficiency score"""
        if facility_id in self.production_metrics:
            return self.production_metrics[facility_id].efficiency
        return 0.0
```

### 5. Custom Blockchain Features

**Create file**: `src/core/extensions.py`

```python
from src.core.blockchain import Blockchain
from typing import Dict, List

class AuditableBlockchain(Blockchain):
    """Blockchain with audit trail"""
    
    def __init__(self, consensus=None):
        super().__init__(consensus)
        self.audit_log: List[Dict] = []
    
    def mine_block(self, validator_id: str):
        """Mine block with audit logging"""
        
        # Log before mining
        self.audit_log.append({
            "action": "mine_start",
            "validator_id": validator_id,
            "pending_transactions": len(self.pending_transactions),
            "timestamp": datetime.now().isoformat()
        })
        
        # Call parent
        block = super().mine_block(validator_id)
        
        # Log after mining
        if block:
            self.audit_log.append({
                "action": "mine_success",
                "validator_id": validator_id,
                "block_index": block.index,
                "block_hash": block.hash(),
                "timestamp": datetime.now().isoformat()
            })
        
        return block
    
    def get_audit_trail(self, validator_id: str = None) -> List[Dict]:
        """Get audit trail"""
        if validator_id:
            return [log for log in self.audit_log 
                   if log.get("validator_id") == validator_id]
        return self.audit_log
```

### 6. Custom API Integration

**Create file**: `src/api/enzyme_api.py`

```python
from flask import Flask, jsonify, request
from src.core.blockchain import Blockchain
from src.contracts.enzyme import EnzymeContract

app = Flask(__name__)
blockchain = None
contract = None

@app.route('/api/enzymes', methods=['GET'])
def list_enzymes():
    """List all enzymes"""
    return jsonify({
        "enzymes": list(contract.enzymes.keys()),
        "count": len(contract.enzymes)
    })

@app.route('/api/enzymes/<enzyme_id>', methods=['GET'])
def get_enzyme(enzyme_id):
    """Get enzyme details"""
    enzyme_info = contract.get_enzyme_info(enzyme_id)
    if not enzyme_info:
        return jsonify({"error": "Enzyme not found"}), 404
    return jsonify(enzyme_info)

@app.route('/api/batches/<batch_id>', methods=['GET'])
def get_batch(batch_id):
    """Get batch details"""
    stats = contract.get_batch_stats(batch_id)
    if not stats:
        return jsonify({"error": "Batch not found"}), 404
    return jsonify(stats)

@app.route('/api/blockchain/status', methods=['GET'])
def blockchain_status():
    """Get blockchain status"""
    return jsonify(blockchain.get_chain_info())

def init_api(bc, contr):
    """Initialize API with blockchain and contract"""
    global blockchain, contract
    blockchain = bc
    contract = contr
```

### 7. Custom Data Persistence

**Create file**: `src/persistence/storage.py`

```python
import json
from typing import Dict, Any
from datetime import datetime

class BlockchainStorage:
    """Persist blockchain to disk"""
    
    def __init__(self, storage_path: str = "blockchain_data.json"):
        self.storage_path = storage_path
        self.data = {
            "blocks": [],
            "validators": {},
            "contracts": {},
            "timestamp": None
        }
    
    def save_blockchain(self, blockchain) -> bool:
        """Save blockchain to disk"""
        try:
            self.data["blocks"] = [
                {
                    "index": block.index,
                    "hash": block.hash(),
                    "validator": block.validator,
                    "transactions": len(block.transactions),
                    "timestamp": block.timestamp
                }
                for block in blockchain.chain
            ]
            
            self.data["timestamp"] = datetime.now().isoformat()
            
            with open(self.storage_path, 'w') as f:
                json.dump(self.data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving blockchain: {e}")
            return False
    
    def load_blockchain(self) -> Dict[str, Any]:
        """Load blockchain from disk"""
        try:
            with open(self.storage_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return None
```

### 8. Custom Monitoring

**Create file**: `src/monitoring/metrics.py`

```python
from typing import Dict
from datetime import datetime, timedelta

class BlockchainMetrics:
    """Monitor blockchain metrics"""
    
    def __init__(self, blockchain):
        self.blockchain = blockchain
        self.metrics_history = []
    
    def collect_metrics(self) -> Dict:
        """Collect current metrics"""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "chain_length": len(self.blockchain.chain),
            "pending_transactions": len(self.blockchain.pending_transactions),
            "total_transactions": sum(
                len(block.transactions) for block in self.blockchain.chain
            ),
            "validators": len(self.blockchain.consensus.authorities),
            "avg_block_size": self._avg_block_size(),
        }
        
        self.metrics_history.append(metrics)
        return metrics
    
    def _avg_block_size(self) -> float:
        """Calculate average block size"""
        if not self.blockchain.chain:
            return 0
        
        total_size = sum(
            len(block.transactions) for block in self.blockchain.chain
        )
        return total_size / len(self.blockchain.chain)
    
    def get_trend(self, hours: int = 1) -> Dict:
        """Get metrics trend over time period"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [
            m for m in self.metrics_history
            if datetime.fromisoformat(m["timestamp"]) > cutoff_time
        ]
        
        return {
            "period": f"{hours} hours",
            "metrics_count": len(recent_metrics),
            "max_chain_length": max((m["chain_length"] for m in recent_metrics), default=0),
            "avg_pending": sum(m["pending_transactions"] for m in recent_metrics) / len(recent_metrics) if recent_metrics else 0
        }
```

## Usage Examples

### Using Custom Consensus

```python
from src.consensus.custom_rules import CustomPoA2Consensus

consensus = CustomPoA2Consensus()
blockchain = Blockchain(consensus)

# Use with custom validation rules
blockchain.consensus.max_transactions_per_block = 50
```

### Using Extended Contracts

```python
from src.contracts.production import ProductionContract, ProductionMetrics

contract = ProductionContract()

# Record metrics
metrics = ProductionMetrics(
    uptime=0.99,
    error_rate=0.01,
    efficiency=0.95,
    cost_per_unit=15.50
)
contract.record_metrics("facility_1", metrics)

# Get efficiency
efficiency = contract.get_facility_efficiency("facility_1")
print(f"Facility efficiency: {efficiency}")
```

### Using Storage

```python
from src.persistence.storage import BlockchainStorage

storage = BlockchainStorage("my_blockchain.json")

# Save blockchain
storage.save_blockchain(blockchain)

# Load later
data = storage.load_blockchain()
```

### Using Monitoring

```python
from src.monitoring.metrics import BlockchainMetrics

metrics_monitor = BlockchainMetrics(blockchain)

# Collect metrics
current_metrics = metrics_monitor.collect_metrics()
print(current_metrics)

# Get trends
trend = metrics_monitor.get_trend(hours=1)
print(f"1-hour trend: {trend}")
```

## Best Practices for Extensions

1. **Inherit from Base Classes**: Extend `Blockchain`, `PoA2Consensus`, or `EnzymeContract`
2. **Override Methods**: Use `super()` to call parent implementations
3. **Add Configuration**: Use class attributes for customizable parameters
4. **Test Extensions**: Write unit tests for new functionality
5. **Document Changes**: Add docstrings and comments
6. **Maintain Compatibility**: Don't break existing APIs
7. **Version Control**: Track changes with meaningful commits
8. **Error Handling**: Add try-catch blocks for robustness

## Common Extensions

| Extension | Location | Purpose |
|-----------|----------|---------|
| Custom Validators | `src/consensus/` | Domain-specific rules |
| Storage Layer | `src/persistence/` | Data durability |
| API Server | `src/api/` | External integration |
| Monitoring | `src/monitoring/` | Performance tracking |
| Reporting | `src/reporting/` | Analytics & insights |
| Integration | `src/integration/` | External systems |

## Integration Points

```
External Systems
      │
      ├─→ API Layer (Flask/FastAPI)
      │
      ├─→ Storage Layer (Database)
      │
      ├─→ Message Queue (RabbitMQ/Kafka)
      │
      └─→ Analytics (ELK Stack)

All connect to Core Blockchain
```

## Next Steps

1. **Read**: Review the ADVANCED_EXAMPLES.py
2. **Extend**: Choose an extension point
3. **Implement**: Create your custom class
4. **Test**: Write unit tests
5. **Integrate**: Connect to main system
6. **Deploy**: Publish your extension

Happy extending! 🚀
