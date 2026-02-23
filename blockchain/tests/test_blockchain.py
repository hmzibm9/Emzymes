"""
Tests for the blockchain system
"""

import pytest
from src.core.block import Transaction, Block, BlockBuilder
from src.consensus.poa2 import PoA2Consensus, Authority
from src.core.blockchain import Blockchain
from src.contracts.enzyme import EnzymeContract, EnzymeType


class TestBlock:
    """Test Block functionality"""
    
    def test_block_creation(self):
        """Test creating a block"""
        block = BlockBuilder() \
            .set_index(1) \
            .set_previous_hash("previous") \
            .set_validator("validator_1") \
            .build()
        
        assert block.index == 1
        assert block.previous_hash == "previous"
        assert block.validator == "validator_1"

    def test_transaction_hash(self):
        """Test transaction hashing"""
        tx = Transaction("alice", "bob", 100)
        hash1 = tx.hash()
        hash2 = tx.hash()
        
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA-256


class TestPoA2:
    """Test PoA2 consensus mechanism"""
    
    def test_register_authority(self):
        """Test registering an authority"""
        consensus = PoA2Consensus(max_authorities=5)
        result = consensus.register_authority("v1", "addr1", "pk1")
        
        assert result == True
        assert "v1" in consensus.authorities

    def test_create_association(self):
        """Test creating associations"""
        consensus = PoA2Consensus(max_authorities=10)
        consensus.register_authority("v1", "addr1", "pk1")
        consensus.register_authority("v2", "addr2", "pk2")
        
        result = consensus.create_association("v1", "v2", 0.7)
        assert result == True
        assert len(consensus.associations) == 1

    def test_validator_score(self):
        """Test validator scoring"""
        consensus = PoA2Consensus()
        consensus.register_authority("v1", "addr1", "pk1")
        
        score = consensus.calculate_validator_score("v1")
        assert 0 <= score <= 100

    def test_reputation_decay(self):
        """Test reputation decay"""
        consensus = PoA2Consensus()
        consensus.register_authority("v1", "addr1", "pk1")
        
        initial_rep = consensus.authorities["v1"].reputation_score
        consensus.decay_reputation()
        after_decay = consensus.authorities["v1"].reputation_score
        
        assert after_decay < initial_rep


class TestBlockchain:
    """Test Blockchain functionality"""
    
    def test_genesis_block(self):
        """Test genesis block creation"""
        blockchain = Blockchain()
        
        assert len(blockchain.chain) == 1
        assert blockchain.chain[0].index == 0
        assert blockchain.chain[0].previous_hash == "0"

    def test_add_transaction(self):
        """Test adding transactions"""
        blockchain = Blockchain()
        
        result = blockchain.add_transaction("alice", "bob", 50)
        assert result == True
        assert len(blockchain.pending_transactions) == 1

    def test_mine_block(self):
        """Test mining a block"""
        blockchain = Blockchain()
        blockchain.consensus.register_authority("v1", "addr1", "pk1")
        blockchain.add_transaction("alice", "bob", 50)
        
        block = blockchain.mine_block("v1")
        
        assert block is not None
        assert block.index == 1
        assert len(blockchain.chain) == 2

    def test_validate_chain(self):
        """Test chain validation"""
        blockchain = Blockchain()
        blockchain.consensus.register_authority("v1", "addr1", "pk1")
        blockchain.add_transaction("alice", "bob", 50)
        blockchain.mine_block("v1")
        
        assert blockchain.validate_chain() == True


class TestEnzymeContract:
    """Test Enzyme Smart Contract"""
    
    def test_register_enzyme(self):
        """Test enzyme registration"""
        contract = EnzymeContract()
        
        result = contract.register_enzyme(
            "enz_1", EnzymeType.PROTEASE, 50.0, 7.0, 37.0, 100.0,
            365, 100.0, "BioTech", "2024-01-01", "2025-01-01"
        )
        
        assert result == True
        assert "enz_1" in contract.enzymes

    def test_enzyme_status_update(self):
        """Test enzyme status update"""
        contract = EnzymeContract()
        contract.register_enzyme(
            "enz_1", EnzymeType.PROTEASE, 50.0, 7.0, 37.0, 100.0,
            365, 100.0, "BioTech", "2024-01-01", "2025-01-01"
        )
        
        from src.contracts.enzyme import EnzymeStatus
        result = contract.update_enzyme_status("enz_1", EnzymeStatus.IN_USE)
        
        assert result == True
        assert contract.enzymes["enz_1"].status == EnzymeStatus.IN_USE

    def test_reaction_workflow(self):
        """Test complete reaction workflow"""
        contract = EnzymeContract()
        contract.register_enzyme(
            "enz_1", EnzymeType.PROTEASE, 50.0, 7.0, 37.0, 100.0,
            365, 100.0, "BioTech", "2024-01-01", "2025-01-01"
        )
        
        # Create reaction
        result = contract.create_reaction("rx_1", "enz_1", "protein", "peptides")
        assert result == True
        
        # Complete reaction
        result = contract.complete_reaction("rx_1", 85.0, 50.0, 25.0, True)
        assert result == True
        assert contract.reactions["rx_1"].success == True

    def test_batch_workflow(self):
        """Test complete batch workflow"""
        contract = EnzymeContract()
        
        # Register enzymes
        for i in range(3):
            contract.register_enzyme(
                f"enz_{i}", EnzymeType.PROTEASE, 50.0, 7.0, 37.0, 100.0,
                365, 100.0, "BioTech", "2024-01-01", "2025-01-01"
            )
        
        # Create batch
        result = contract.create_batch("batch_1", ["enz_0", "enz_1", "enz_2"], "product_x")
        assert result == True
        
        # Get batch stats
        stats = contract.get_batch_stats("batch_1")
        assert stats is not None
        assert stats["batch_id"] == "batch_1"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
