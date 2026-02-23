"""
Proof of Authority and Association (PoA2) Consensus Mechanism
Combines authority-based validation with association/reputation scores
"""

import hashlib
import time
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class Authority:
    """Represents an authority node in the PoA2 network"""
    node_id: str
    address: str
    public_key: str
    reputation_score: float = 100.0
    validation_count: int = 0
    last_validation: Optional[datetime] = None
    is_active: bool = True
    associations: List[str] = field(default_factory=list)  # Associated nodes


@dataclass
class Association:
    """Represents an association between validators"""
    validator_a: str
    validator_b: str
    strength: float = 0.5  # 0 to 1
    timestamp: datetime = field(default_factory=datetime.now)


class PoA2Consensus:
    """Proof of Authority and Association consensus mechanism"""

    def __init__(self, max_authorities: int = 21):
        self.authorities: Dict[str, Authority] = {}
        self.associations: List[Association] = []
        self.max_authorities = max_authorities
        self.reputation_decay_factor = 0.95
        self.reputation_decay_interval = 3600  # 1 hour in seconds

    def register_authority(
        self, 
        node_id: str, 
        address: str, 
        public_key: str
    ) -> bool:
        """Register a new authority node"""
        if len(self.authorities) >= self.max_authorities:
            return False
        
        if node_id in self.authorities:
            return False

        self.authorities[node_id] = Authority(
            node_id=node_id,
            address=address,
            public_key=public_key,
        )
        return True

    def remove_authority(self, node_id: str) -> bool:
        """Remove an authority node"""
        if node_id in self.authorities:
            del self.authorities[node_id]
            return True
        return False

    def create_association(
        self, 
        validator_a: str, 
        validator_b: str, 
        strength: float = 0.5
    ) -> bool:
        """Create an association between two validators"""
        if validator_a not in self.authorities or validator_b not in self.authorities:
            return False

        # Check if association already exists
        for assoc in self.associations:
            if (assoc.validator_a == validator_a and assoc.validator_b == validator_b) or \
               (assoc.validator_a == validator_b and assoc.validator_b == validator_a):
                return False

        # Update associations list
        self.authorities[validator_a].associations.append(validator_b)
        self.authorities[validator_b].associations.append(validator_a)

        self.associations.append(Association(
            validator_a=validator_a,
            validator_b=validator_b,
            strength=min(1.0, max(0.0, strength)),
        ))
        return True

    def validate_block(
        self, 
        validator_id: str, 
        block_hash: str,
        block_index: int
    ) -> Tuple[bool, str]:
        """Validate if a validator is allowed to validate this block"""
        
        # Check if validator exists and is active
        if validator_id not in self.authorities:
            return False, "Validator not registered"
        
        authority = self.authorities[validator_id]
        if not authority.is_active:
            return False, "Validator is inactive"

        # Check reputation threshold
        if authority.reputation_score < 50.0:
            return False, "Reputation score too low"

        # PoA2: Check rotation - validator shouldn't validate consecutive blocks
        # (This would be checked against the last block validator)

        return True, "Validation allowed"

    def update_reputation(
        self, 
        validator_id: str, 
        adjustment: float,
        reason: str = "validation"
    ) -> bool:
        """Update validator's reputation score"""
        if validator_id not in self.authorities:
            return False

        authority = self.authorities[validator_id]
        authority.reputation_score = max(0, min(100, authority.reputation_score + adjustment))
        authority.validation_count += 1
        authority.last_validation = datetime.now()

        return True

    def decay_reputation(self) -> None:
        """Apply reputation decay to all authorities"""
        for authority in self.authorities.values():
            authority.reputation_score *= self.reputation_decay_factor

    def calculate_validator_score(self, validator_id: str) -> float:
        """Calculate composite score for validator based on reputation and associations"""
        if validator_id not in self.authorities:
            return 0.0

        authority = self.authorities[validator_id]
        base_score = authority.reputation_score

        # Add bonus for associations with high-reputation nodes
        association_bonus = 0.0
        for associated_id in authority.associations:
            if associated_id in self.authorities:
                associated_rep = self.authorities[associated_id].reputation_score
                association_bonus += associated_rep * 0.1 / len(authority.associations)

        return min(100.0, base_score + association_bonus)

    def select_validator(self, block_index: int) -> Optional[str]:
        """Select next validator using PoA2 mechanism"""
        active_authorities = [
            (auth_id, auth) for auth_id, auth in self.authorities.items()
            if auth.is_active and auth.reputation_score >= 50.0
        ]

        if not active_authorities:
            return None

        # Score each authority
        scores = {
            auth_id: self.calculate_validator_score(auth_id)
            for auth_id, _ in active_authorities
        }

        # Select validator with highest score
        selected = max(scores.items(), key=lambda x: x[1])
        return selected[0]

    def get_network_stats(self) -> Dict:
        """Get statistics about the PoA2 network"""
        active_count = sum(1 for auth in self.authorities.values() if auth.is_active)
        avg_reputation = (
            sum(auth.reputation_score for auth in self.authorities.values()) / 
            len(self.authorities) if self.authorities else 0
        )

        return {
            "total_authorities": len(self.authorities),
            "active_authorities": active_count,
            "total_associations": len(self.associations),
            "average_reputation": avg_reputation,
            "max_reputation": max(
                (auth.reputation_score for auth in self.authorities.values()), 
                default=0
            ),
        }
