"""
Main Blockchain implementation with PoA2 consensus
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from src.core.block import Block, Transaction, BlockBuilder
from src.consensus.poa2 import PoA2Consensus


class Blockchain:
    """Main blockchain implementation"""

    def __init__(self, consensus: Optional[PoA2Consensus] = None):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.consensus = consensus or PoA2Consensus()
        self.mining_difficulty = 4  # Number of leading zeros required in hash
        
        # Create genesis block
        self._create_genesis_block()

    def _create_genesis_block(self) -> None:
        """Create the first block in the chain"""
        genesis_block = BlockBuilder() \
            .set_index(0) \
            .set_timestamp(datetime.now().isoformat()) \
            .set_previous_hash("0") \
            .set_validator("genesis") \
            .set_proof(1) \
            .build()
        
        self.chain.append(genesis_block)

    def add_transaction(
        self, 
        sender: str, 
        recipient: str, 
        amount: float,
        enzyme_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Add a pending transaction"""
        transaction = Transaction(
            sender=sender,
            recipient=recipient,
            amount=amount,
            data=enzyme_data or {}
        )
        self.pending_transactions.append(transaction)
        return True

    def validate_transaction(self, transaction: Transaction) -> bool:
        """Validate a transaction"""
        if transaction.amount <= 0:
            return False
        if not transaction.sender or not transaction.recipient:
            return False
        return True

    def get_balance(self, address: str) -> float:
        """Get balance for an address"""
        balance = 0.0
        
        for block in self.chain:
            for tx in block.transactions:
                if tx.recipient == address:
                    balance += tx.amount
                if tx.sender == address:
                    balance -= tx.amount
        
        return balance

    def mine_block(self, validator_id: str) -> Optional[Block]:
        """Mine a new block (PoA2 validation)"""
        
        # Validate that validator can create blocks
        can_validate, msg = self.consensus.validate_block(
            validator_id, 
            "", 
            len(self.chain)
        )
        
        if not can_validate:
            print(f"Validation failed: {msg}")
            return None

        # Validate pending transactions
        valid_transactions = [
            tx for tx in self.pending_transactions 
            if self.validate_transaction(tx)
        ]

        if not valid_transactions and len(self.chain) > 1:
            print("No valid transactions to mine")
            return None

        # Get previous block
        previous_block = self.chain[-1]

        # Create new block
        new_block = BlockBuilder() \
            .set_index(len(self.chain)) \
            .set_timestamp(datetime.now().isoformat()) \
            .set_previous_hash(previous_block.hash()) \
            .set_validator(validator_id) \
            .build()

        # Add transactions
        for tx in valid_transactions:
            new_block.transactions.append(tx)

        # Get associated validators for this block
        if validator_id in self.consensus.authorities:
            new_block.associations = self.consensus.authorities[validator_id].associations

        # Perform proof of authority (lightweight)
        new_block.proof = self._calculate_proof_of_authority(validator_id)

        # Add block to chain
        self.chain.append(new_block)

        # Update consensus state
        self.consensus.update_reputation(validator_id, 5.0, "block_mined")

        # Clear pending transactions
        self.pending_transactions.clear()

        return new_block

    def _calculate_proof_of_authority(self, validator_id: str) -> int:
        """Calculate proof of authority score"""
        if validator_id not in self.consensus.authorities:
            return 1
        
        authority = self.consensus.authorities[validator_id]
        base_proof = int(authority.reputation_score * 10)
        
        return max(1, base_proof)

    def validate_chain(self) -> bool:
        """Validate entire blockchain integrity"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Verify previous hash
            if current_block.previous_hash != previous_block.hash():
                print(f"Invalid previous hash at block {i}")
                return False

            # Verify block structure
            if current_block.index != i:
                print(f"Invalid index at block {i}")
                return False

        return True

    def get_chain_info(self) -> Dict[str, Any]:
        """Get information about the blockchain"""
        return {
            "length": len(self.chain),
            "pending_transactions": len(self.pending_transactions),
            "is_valid": self.validate_chain(),
            "consensus_stats": self.consensus.get_network_stats(),
        }

    def get_block(self, index: int) -> Optional[Block]:
        """Get block by index"""
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def get_latest_block(self) -> Block:
        """Get the latest block in the chain"""
        return self.chain[-1]

    def print_chain(self) -> None:
        """Print blockchain details"""
        for block in self.chain:
            print(f"\n{'='*50}")
            print(f"Block #{block.index}")
            print(f"Timestamp: {block.timestamp}")
            print(f"Validator: {block.validator}")
            print(f"Transactions: {len(block.transactions)}")
            print(f"Hash: {block.hash()}")
            print(f"Previous Hash: {block.previous_hash}")
            print(f"Proof: {block.proof}")
            if block.associations:
                print(f"Associations: {', '.join(block.associations)}")
