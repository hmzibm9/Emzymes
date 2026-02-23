"""
Local training and simulation environment for the blockchain
"""

import random
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus
from src.contracts.enzyme import EnzymeContract, EnzymeType, EnzymeStatus


class BlockchainSimulator:
    """Simulates blockchain operations locally for training and testing"""

    def __init__(self, num_validators: int = 5):
        self.consensus = PoA2Consensus(max_authorities=num_validators)
        self.blockchain = Blockchain(self.consensus)
        self.enzyme_contract = EnzymeContract()
        self.validators: Dict[str, str] = {}
        self.simulation_log: List[Dict[str, Any]] = []
        
        self._setup_validators(num_validators)

    def _setup_validators(self, num_validators: int) -> None:
        """Initialize validator nodes"""
        for i in range(num_validators):
            validator_id = f"validator_{i}"
            address = f"0x{i:040x}"
            public_key = f"pk_{i}"
            
            self.validators[validator_id] = address
            self.consensus.register_authority(validator_id, address, public_key)

        # Create associations between validators (form a mesh network)
        validator_ids = list(self.validators.keys())
        for i, validator_a in enumerate(validator_ids):
            # Connect to next 2 validators
            for j in range(1, min(3, len(validator_ids))):
                validator_b = validator_ids[(i + j) % len(validator_ids)]
                strength = random.uniform(0.6, 0.95)
                self.consensus.create_association(validator_a, validator_b, strength)

        self._log_event("validators_initialized", f"Initialized {num_validators} validators")

    def setup_enzymes(self, num_enzymes: int = 10) -> None:
        """Setup initial enzymes in the contract"""
        enzyme_types = list(EnzymeType)
        
        for i in range(num_enzymes):
            enzyme_id = f"enzyme_{i:03d}"
            enzyme_type = random.choice(enzyme_types)
            
            production_date = (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat()
            expiration_date = (datetime.now() + timedelta(days=random.randint(60, 180))).isoformat()
            
            self.enzyme_contract.register_enzyme(
                enzyme_id=enzyme_id,
                enzyme_type=enzyme_type,
                concentration=random.uniform(10.0, 100.0),
                ph_optimum=random.uniform(5.0, 9.0),
                temperature_optimum=random.uniform(25.0, 65.0),
                activity_rate=random.uniform(50.0, 500.0),
                shelf_life=random.randint(60, 365),
                cost=random.uniform(50.0, 500.0),
                manufacturer=f"BioTech_Labs_{random.randint(1, 5)}",
                production_date=production_date,
                expiration_date=expiration_date,
            )

        self._log_event("enzymes_setup", f"Initialized {num_enzymes} enzymes")

    def simulate_batch_production(
        self, 
        batch_id: str, 
        num_reactions: int = 5,
        validator_id: Optional[str] = None
    ) -> bool:
        """Simulate a complete batch production cycle"""
        
        # Select random enzymes
        enzyme_ids = random.sample(list(self.enzyme_contract.enzymes.keys()), 
                                  min(3, len(self.enzyme_contract.enzymes)))
        
        if not enzyme_ids:
            return False

        # Create batch
        target_product = f"Product_{random.randint(1000, 9999)}"
        if not self.enzyme_contract.create_batch(batch_id, enzyme_ids, target_product):
            return False

        self._log_event("batch_created", f"Batch {batch_id} created")

        # Simulate reactions
        for i in range(num_reactions):
            reaction_id = f"{batch_id}_reaction_{i}"
            enzyme_id = random.choice(enzyme_ids)
            
            substrate = f"Substrate_{random.randint(1, 100)}"
            product = f"Product_{random.randint(1, 100)}"
            
            # Create reaction
            self.enzyme_contract.create_reaction(
                reaction_id=reaction_id,
                enzyme_id=enzyme_id,
                substrate=substrate,
                product=product,
                temperature=random.uniform(25.0, 65.0),
                ph=random.uniform(5.0, 9.0),
            )

            # Simulate reaction completion
            success = random.random() > 0.1  # 90% success rate
            yield_percentage = random.uniform(60, 95) if success else random.uniform(10, 50)
            yield_amount = random.uniform(10.0, 100.0) if success else random.uniform(1.0, 10.0)
            cost = random.uniform(20.0, 100.0)

            self.enzyme_contract.complete_reaction(
                reaction_id=reaction_id,
                yield_percentage=yield_percentage,
                yield_amount=yield_amount,
                cost=cost,
                success=success,
                notes=f"Temperature: {random.uniform(25, 65):.1f}C"
            )

            self.enzyme_contract.add_reaction_to_batch(batch_id, reaction_id)
            self._log_event("reaction_completed", f"{reaction_id}: {yield_percentage:.1f}% yield")

        # Complete batch
        quality_score = random.uniform(70.0, 99.0)
        self.enzyme_contract.complete_batch(batch_id, quality_score)

        # Add to blockchain
        if not validator_id:
            validator_id = random.choice(list(self.validators.keys()))

        batch_data = self.enzyme_contract.export_batch_data(batch_id)
        if batch_data:
            self.blockchain.add_transaction(
                sender=validator_id,
                recipient="enzyme_registry",
                amount=batch_data["total_cost"],
                enzyme_data=batch_data
            )

            # Mine block
            block = self.blockchain.mine_block(validator_id)
            if block:
                self._log_event("block_mined", f"Block #{block.index} mined by {validator_id}")
                self.consensus.update_reputation(validator_id, 5.0)

        return True

    def run_training_simulation(self, num_batches: int = 10) -> None:
        """Run a complete training simulation"""
        print(f"\n{'='*60}")
        print("BLOCKCHAIN TRAINING SIMULATION")
        print(f"{'='*60}\n")

        self.setup_enzymes(15)

        print(f"Running simulation with {num_batches} batches...\n")

        for i in range(num_batches):
            batch_id = f"batch_{i:03d}"
            validator_id = random.choice(list(self.validators.keys()))
            
            print(f"Processing {batch_id}...")
            self.simulate_batch_production(batch_id, num_reactions=random.randint(3, 7))
            print(f"  ✓ Batch completed and recorded on blockchain\n")

        print(f"\n{'='*60}")
        print("SIMULATION COMPLETE")
        print(f"{'='*60}\n")

        self.print_summary()

    def print_summary(self) -> None:
        """Print simulation summary"""
        chain_info = self.blockchain.get_chain_info()
        consensus_stats = self.consensus.get_network_stats()

        print("BLOCKCHAIN STATUS:")
        print(f"  Chain Length: {chain_info['length']}")
        print(f"  Valid: {chain_info['is_valid']}")
        print(f"  Pending Transactions: {chain_info['pending_transactions']}")

        print("\nCONSENSUS NETWORK:")
        print(f"  Total Authorities: {consensus_stats['total_authorities']}")
        print(f"  Active Authorities: {consensus_stats['active_authorities']}")
        print(f"  Associations: {consensus_stats['total_associations']}")
        print(f"  Average Reputation: {consensus_stats['average_reputation']:.2f}")

        print("\nENZYME CONTRACT:")
        print(f"  Registered Enzymes: {len(self.enzyme_contract.enzymes)}")
        print(f"  Total Reactions: {len(self.enzyme_contract.reactions)}")
        print(f"  Total Batches: {len(self.enzyme_contract.batches)}")
        print(f"  Transactions: {len(self.enzyme_contract.transaction_history)}")

        print("\nVALIDATOR REPUTATION SCORES:")
        for validator_id in sorted(self.validators.keys()):
            if validator_id in self.consensus.authorities:
                authority = self.consensus.authorities[validator_id]
                print(f"  {validator_id}: {authority.reputation_score:.2f} "
                      f"(validations: {authority.validation_count})")

    def get_validator_earnings(self) -> Dict[str, float]:
        """Calculate earnings for each validator"""
        earnings = {}
        
        for validator_id in self.validators.keys():
            total_earned = 0.0
            for block in self.blockchain.chain:
                if block.validator == validator_id:
                    for tx in block.transactions:
                        if tx.sender == validator_id:
                            total_earned += tx.amount
            
            earnings[validator_id] = total_earned

        return earnings

    def _log_event(self, event_type: str, message: str) -> None:
        """Log simulation event"""
        self.simulation_log.append({
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "message": message,
        })

    def export_results(self) -> Dict[str, Any]:
        """Export simulation results"""
        return {
            "blockchain": {
                "chain_length": len(self.blockchain.chain),
                "is_valid": self.blockchain.validate_chain(),
                "blocks": [
                    {
                        "index": block.index,
                        "validator": block.validator,
                        "transactions": len(block.transactions),
                        "hash": block.hash(),
                    }
                    for block in self.blockchain.chain[:5]  # First 5 blocks
                ]
            },
            "consensus": self.consensus.get_network_stats(),
            "enzyme_contract": {
                "enzymes": len(self.enzyme_contract.enzymes),
                "reactions": len(self.enzyme_contract.reactions),
                "batches": len(self.enzyme_contract.batches),
            },
            "simulation_log": self.simulation_log[-10:],  # Last 10 events
        }
