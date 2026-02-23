"""
Advanced Examples - Production-Ready Code Patterns
"""

from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus, Authority
from src.contracts.enzyme import EnzymeContract, EnzymeType, EnzymeStatus
from src.training import BlockchainSimulator
from typing import Dict, List
import json
from datetime import datetime


# ============================================================================
# Example 1: Multi-Facility Network
# ============================================================================

class MultiFacilityNetwork:
    """Manage enzyme production across multiple facilities"""
    
    def __init__(self, num_facilities: int = 3):
        self.facilities: Dict[str, Blockchain] = {}
        self.consensus = PoA2Consensus(max_authorities=num_facilities * 3)
        self.enzyme_contract = EnzymeContract()
        
        self._setup_facilities(num_facilities)

    def _setup_facilities(self, num_facilities: int) -> None:
        """Setup blockchain for each facility"""
        for i in range(num_facilities):
            facility_id = f"facility_{i}"
            blockchain = Blockchain(self.consensus)
            self.facilities[facility_id] = blockchain
            
            # Register facility validators
            for j in range(3):
                validator_id = f"facility_{i}_validator_{j}"
                self.consensus.register_authority(
                    validator_id,
                    f"0x{i}{j:039x}",
                    f"public_key_{i}_{j}"
                )

    def execute_cross_facility_transfer(
        self, 
        source_facility: str,
        target_facility: str,
        enzyme_id: str,
        amount: float
    ) -> bool:
        """Transfer enzyme between facilities"""
        
        # Record at source facility
        source_blockchain = self.facilities[source_facility]
        source_blockchain.add_transaction(
            sender=source_facility,
            recipient=target_facility,
            amount=amount,
            enzyme_data={
                "enzyme_id": enzyme_id,
                "transfer_type": "cross_facility"
            }
        )
        
        # Mine at source
        validator_id = f"{source_facility}_validator_0"
        block_source = source_blockchain.mine_block(validator_id)
        
        # Mirror at target facility
        target_blockchain = self.facilities[target_facility]
        target_blockchain.add_transaction(
            sender=source_facility,
            recipient=target_facility,
            amount=amount,
            enzyme_data={
                "enzyme_id": enzyme_id,
                "transfer_type": "cross_facility"
            }
        )
        
        validator_id_target = f"{target_facility}_validator_0"
        block_target = target_blockchain.mine_block(validator_id_target)
        
        return block_source is not None and block_target is not None

    def get_network_status(self) -> Dict:
        """Get status of all facilities"""
        status = {}
        for facility_id, blockchain in self.facilities.items():
            status[facility_id] = {
                "chain_length": len(blockchain.chain),
                "is_valid": blockchain.validate_chain(),
                "pending_transactions": len(blockchain.pending_transactions),
            }
        return status


# ============================================================================
# Example 2: Quality Control with Automated Actions
# ============================================================================

class QualityControlledProduction:
    """Production with automatic quality checks and penalties"""
    
    QUALITY_THRESHOLDS = {
        "excellent": 90.0,      # 90-100% yield
        "good": 75.0,          # 75-89% yield
        "acceptable": 60.0,     # 60-74% yield
        "poor": 0.0             # <60% yield
    }
    
    REPUTATION_ADJUSTMENTS = {
        "excellent": 10.0,
        "good": 5.0,
        "acceptable": 0.0,
        "poor": -15.0
    }

    def __init__(self):
        self.consensus = PoA2Consensus()
        self.blockchain = Blockchain(self.consensus)
        self.enzyme_contract = EnzymeContract()
        self.audit_log: List[Dict] = []

    def run_quality_controlled_batch(
        self,
        batch_id: str,
        enzyme_ids: List[str],
        target_product: str,
        validator_id: str
    ) -> bool:
        """Run batch with automatic quality control"""
        
        # Create batch
        if not self.enzyme_contract.create_batch(batch_id, enzyme_ids, target_product):
            return False

        # Run 5 reactions
        quality_scores = []
        for i in range(5):
            reaction_id = f"{batch_id}_reaction_{i}"
            enzyme_id = enzyme_ids[i % len(enzyme_ids)]
            
            # Create and execute reaction
            self.enzyme_contract.create_reaction(
                reaction_id, enzyme_id, "substrate", "product"
            )
            
            # Simulate results
            import random
            yield_percentage = random.uniform(55.0, 95.0)
            self.enzyme_contract.complete_reaction(
                reaction_id, yield_percentage, 50.0, 25.0
            )
            
            quality_scores.append(yield_percentage)
            
            # Record to blockchain
            self.blockchain.add_transaction(
                sender=validator_id,
                recipient="quality_control",
                amount=25.0,
                enzyme_data={
                    "reaction_id": reaction_id,
                    "yield": yield_percentage
                }
            )

        # Calculate overall quality
        avg_quality = sum(quality_scores) / len(quality_scores)
        quality_rating = self._get_quality_rating(avg_quality)

        # Update validator reputation based on quality
        reputation_adjustment = self.REPUTATION_ADJUSTMENTS[quality_rating]
        self.consensus.update_reputation(validator_id, reputation_adjustment)

        # Complete batch
        self.enzyme_contract.complete_batch(batch_id, avg_quality)

        # Mine block
        block = self.blockchain.mine_block(validator_id)

        # Log audit entry
        self.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "batch_id": batch_id,
            "quality_rating": quality_rating,
            "avg_quality": avg_quality,
            "reputation_adjustment": reputation_adjustment,
            "validator_id": validator_id,
            "block_hash": block.hash() if block else None
        })

        return block is not None

    def _get_quality_rating(self, yield_percentage: float) -> str:
        """Determine quality rating from yield"""
        if yield_percentage >= self.QUALITY_THRESHOLDS["excellent"]:
            return "excellent"
        elif yield_percentage >= self.QUALITY_THRESHOLDS["good"]:
            return "good"
        elif yield_percentage >= self.QUALITY_THRESHOLDS["acceptable"]:
            return "acceptable"
        else:
            return "poor"

    def get_audit_report(self, batch_id: str = None) -> List[Dict]:
        """Get audit log for batch or all"""
        if batch_id:
            return [log for log in self.audit_log if log["batch_id"] == batch_id]
        return self.audit_log


# ============================================================================
# Example 3: Regulatory Compliance Tracking
# ============================================================================

class RegulatoryCompliance:
    """Track compliance with regulatory requirements"""
    
    REQUIRED_FIELDS = [
        "batch_id",
        "enzyme_type",
        "concentration",
        "temperature",
        "ph",
        "yield_percentage",
        "batch_date",
        "expiration_date",
        "quality_score",
        "validator_id"
    ]

    def __init__(self):
        self.blockchain = Blockchain()
        self.compliance_records: Dict = {}

    def record_compliant_batch(self, batch_data: Dict) -> bool:
        """Record batch with compliance verification"""
        
        # Verify all required fields
        if not self._verify_compliance(batch_data):
            return False

        # Add to blockchain
        batch_id = batch_data.get("batch_id")
        self.blockchain.add_transaction(
            sender=batch_data.get("validator_id"),
            recipient="regulatory_authority",
            amount=batch_data.get("quality_score", 0),
            enzyme_data=batch_data
        )

        # Mine block
        block = self.blockchain.mine_block(batch_data.get("validator_id"))
        
        # Store compliance record
        if block:
            self.compliance_records[batch_id] = {
                "batch_data": batch_data,
                "block_hash": block.hash(),
                "timestamp": datetime.now().isoformat(),
                "compliance_verified": True
            }

        return block is not None

    def _verify_compliance(self, batch_data: Dict) -> bool:
        """Verify batch meets all compliance requirements"""
        
        # Check required fields
        for field in self.REQUIRED_FIELDS:
            if field not in batch_data:
                print(f"Missing required field: {field}")
                return False

        # Check value constraints
        if not (0 <= batch_data["yield_percentage"] <= 100):
            print("Invalid yield percentage")
            return False

        if not (0 <= batch_data["quality_score"] <= 100):
            print("Invalid quality score")
            return False

        # Check dates
        try:
            batch_date = datetime.fromisoformat(batch_data["batch_date"])
            exp_date = datetime.fromisoformat(batch_data["expiration_date"])
            if batch_date >= exp_date:
                print("Batch date after expiration date")
                return False
        except ValueError:
            print("Invalid date format")
            return False

        return True

    def generate_compliance_report(self) -> Dict:
        """Generate compliance report"""
        return {
            "total_batches": len(self.compliance_records),
            "compliant_batches": sum(
                1 for record in self.compliance_records.values()
                if record["compliance_verified"]
            ),
            "blockchain_valid": self.blockchain.validate_chain(),
            "chain_length": len(self.blockchain.chain),
            "records": list(self.compliance_records.values())
        }


# ============================================================================
# Example 4: Analytics and Reporting
# ============================================================================

class ProductionAnalytics:
    """Analyze production data from blockchain"""

    def __init__(self, blockchain: Blockchain, enzyme_contract: EnzymeContract):
        self.blockchain = blockchain
        self.enzyme_contract = enzyme_contract

    def get_validator_performance(self) -> Dict[str, Dict]:
        """Get performance metrics for each validator"""
        performance = {}

        for block in self.blockchain.chain:
            validator_id = block.validator
            if validator_id not in performance:
                performance[validator_id] = {
                    "blocks_mined": 0,
                    "total_transactions": 0,
                    "total_revenue": 0.0,
                    "avg_transactions": 0.0
                }

            performance[validator_id]["blocks_mined"] += 1
            performance[validator_id]["total_transactions"] += len(block.transactions)
            
            for tx in block.transactions:
                performance[validator_id]["total_revenue"] += tx.amount

        # Calculate averages
        for validator_id, data in performance.items():
            if data["blocks_mined"] > 0:
                data["avg_transactions"] = data["total_transactions"] / data["blocks_mined"]

        return performance

    def get_enzyme_usage_report(self) -> Dict[str, Dict]:
        """Get usage statistics for each enzyme"""
        report = {}

        for enzyme_id, enzyme in self.enzyme_contract.enzymes.items():
            # Count reactions using this enzyme
            reactions = [
                rx for rx in self.enzyme_contract.reactions.values()
                if rx.enzyme_id == enzyme_id
            ]

            report[enzyme_id] = {
                "type": enzyme.enzyme_type.value,
                "total_reactions": len(reactions),
                "successful_reactions": sum(1 for rx in reactions if rx.success),
                "avg_yield": sum(rx.yield_percentage for rx in reactions) / len(reactions) if reactions else 0,
                "total_cost": sum(rx.cost for rx in reactions),
            }

        return report

    def get_batch_performance_trends(self) -> List[Dict]:
        """Analyze batch performance trends"""
        trends = []

        for batch_id, batch in self.enzyme_contract.batches.items():
            trends.append({
                "batch_id": batch_id,
                "status": batch.status,
                "reactions": len(batch.reactions),
                "total_yield": batch.total_yield,
                "total_cost": batch.total_cost,
                "quality_score": batch.quality_score,
                "cost_per_unit": batch.total_cost / batch.total_yield if batch.total_yield > 0 else 0,
                "efficiency": (batch.total_yield / batch.total_cost * 100) if batch.total_cost > 0 else 0
            })

        return sorted(trends, key=lambda x: x["quality_score"], reverse=True)


# ============================================================================
# Example Usage
# ============================================================================

def main():
    """Demonstrate advanced features"""
    
    print("="*70)
    print("ADVANCED BLOCKCHAIN EXAMPLES")
    print("="*70)

    # Example 1: Multi-Facility Network
    print("\n1. MULTI-FACILITY NETWORK")
    print("-" * 70)
    network = MultiFacilityNetwork(num_facilities=3)
    network.execute_cross_facility_transfer("facility_0", "facility_1", "enz_001", 50.0)
    print("Network Status:", json.dumps(network.get_network_status(), indent=2))

    # Example 2: Quality Control
    print("\n2. QUALITY CONTROLLED PRODUCTION")
    print("-" * 70)
    qc = QualityControlledProduction()
    qc.consensus.register_authority("validator_1", "0x123", "pk_123")
    for i in range(3):
        enzyme_ids = [f"enzyme_{j}" for j in range(3)]
        qc.run_quality_controlled_batch(
            f"batch_{i}",
            enzyme_ids,
            "target_product",
            "validator_1"
        )
    
    print("Quality Control Audit Log:")
    for entry in qc.audit_log:
        print(f"  {entry['batch_id']}: {entry['quality_rating'].upper()} "
              f"(Yield: {entry['avg_quality']:.1f}%)")

    # Example 3: Regulatory Compliance
    print("\n3. REGULATORY COMPLIANCE TRACKING")
    print("-" * 70)
    compliance = RegulatoryCompliance()
    compliance.blockchain.consensus.register_authority("validator_compliance", "0xc0m", "pk_com")
    
    batch_data = {
        "batch_id": "REG_BATCH_001",
        "enzyme_type": "PROTEASE",
        "concentration": 50.0,
        "temperature": 37.0,
        "ph": 7.5,
        "yield_percentage": 88.5,
        "batch_date": "2024-01-01T10:00:00",
        "expiration_date": "2025-01-01T10:00:00",
        "quality_score": 92.0,
        "validator_id": "validator_compliance"
    }
    
    if compliance.record_compliant_batch(batch_data):
        print("✓ Batch recorded with compliance verification")
    
    report = compliance.generate_compliance_report()
    print(f"Compliance Report: {json.dumps(report, indent=2)}")

    print("\n✓ All advanced examples completed successfully!")


if __name__ == "__main__":
    main()
