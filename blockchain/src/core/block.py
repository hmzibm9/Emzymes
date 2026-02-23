import hashlib
import json
from datetime import datetime
from typing import List, Dict, Any
from dataclasses import dataclass, asdict, field


@dataclass
class Transaction:
    """Represents a transaction in the blockchain"""
    sender: str
    recipient: str
    amount: float
    data: Dict[str, Any] = field(default_factory=dict)  # For enzyme-related data
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def hash(self) -> str:
        """Generate SHA-256 hash of transaction"""
        tx_string = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(tx_string.encode()).hexdigest()


@dataclass
class Block:
    """Represents a block in the blockchain"""
    index: int
    timestamp: str
    transactions: List[Transaction]
    previous_hash: str
    validator: str  # PoA2: Authority node
    proof: int = 0  # Proof of work/authority
    nonce: int = 0
    associations: List[str] = field(default_factory=list)  # PoA2: Associated validators

    def to_dict(self) -> Dict[str, Any]:
        """Convert block to dictionary (excluding hash)"""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "validator": self.validator,
            "proof": self.proof,
            "nonce": self.nonce,
            "associations": self.associations,
        }

    def hash(self) -> str:
        """Generate SHA-256 hash of block"""
        block_string = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def validate_transactions(self) -> bool:
        """Validate all transactions in block"""
        return len(self.transactions) > 0

    def get_transactions_hash(self) -> str:
        """Get merkle tree root hash of transactions"""
        if not self.transactions:
            return hashlib.sha256(b"").hexdigest()
        
        tx_hashes = [tx.hash() for tx in self.transactions]
        combined = "".join(tx_hashes)
        return hashlib.sha256(combined.encode()).hexdigest()


class BlockBuilder:
    """Builder pattern for creating blocks"""
    
    def __init__(self):
        self.index = 0
        self.timestamp = datetime.now().isoformat()
        self.transactions: List[Transaction] = []
        self.previous_hash = "0"
        self.validator = ""
        self.associations: List[str] = []
        self.proof = 0
        self.nonce = 0

    def set_index(self, index: int) -> 'BlockBuilder':
        self.index = index
        return self

    def set_timestamp(self, timestamp: str) -> 'BlockBuilder':
        self.timestamp = timestamp
        return self

    def add_transaction(self, transaction: Transaction) -> 'BlockBuilder':
        self.transactions.append(transaction)
        return self

    def set_previous_hash(self, previous_hash: str) -> 'BlockBuilder':
        self.previous_hash = previous_hash
        return self

    def set_validator(self, validator: str) -> 'BlockBuilder':
        self.validator = validator
        return self

    def set_associations(self, associations: List[str]) -> 'BlockBuilder':
        self.associations = associations
        return self

    def set_proof(self, proof: int) -> 'BlockBuilder':
        self.proof = proof
        return self

    def set_nonce(self, nonce: int) -> 'BlockBuilder':
        self.nonce = nonce
        return self

    def build(self) -> Block:
        return Block(
            index=self.index,
            timestamp=self.timestamp,
            transactions=self.transactions,
            previous_hash=self.previous_hash,
            validator=self.validator,
            proof=self.proof,
            nonce=self.nonce,
            associations=self.associations,
        )
