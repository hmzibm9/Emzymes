"""
Enzyme Smart Contracts for Industrial Usage
Manages enzyme properties, reactions, and production processes
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EnzymeType(Enum):
    PROTEASE = "protease"
    LIPASE = "lipase"
    AMYLASE = "amylase"
    CELLULOSE = "cellulose"
    KINASE = "kinase"
    LIGASE = "ligase"
    POLYMERASE = "polymerase"
    OTHER = "other"


class EnzymeStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEGRADED = "degraded"
    STORED = "stored"
    IN_USE = "in_use"


@dataclass
class EnzymeProperties:
    """Properties of an enzyme"""
    enzyme_id: str
    enzyme_type: EnzymeType
    concentration: float  # mol/L
    ph_optimum: float
    temperature_optimum: float  # Celsius
    activity_rate: float  # units/mL/min
    shelf_life: int  # days
    cost: float
    manufacturer: str
    production_date: str
    expiration_date: str
    status: EnzymeStatus = EnzymeStatus.ACTIVE


@dataclass
class ReactionData:
    """Data about a reaction"""
    reaction_id: str
    enzyme_id: str
    substrate: str
    product: str
    start_time: str
    end_time: Optional[str] = None
    temperature: float = 37.0
    ph: float = 7.0
    yield_percentage: float = 0.0
    yield_amount: float = 0.0
    cost: float = 0.0
    success: bool = False
    notes: str = ""


@dataclass
class ProductionBatch:
    """Represents a production batch"""
    batch_id: str
    enzyme_ids: List[str]
    target_product: str
    start_date: str
    end_date: Optional[str] = None
    status: str = "active"
    total_yield: float = 0.0
    total_cost: float = 0.0
    reactions: List[ReactionData] = field(default_factory=list)
    quality_score: float = 0.0


class EnzymeContract:
    """Smart contract for enzyme management"""

    def __init__(self):
        self.enzymes: Dict[str, EnzymeProperties] = {}
        self.reactions: Dict[str, ReactionData] = {}
        self.batches: Dict[str, ProductionBatch] = {}
        self.transaction_history: List[Dict[str, Any]] = []

    def register_enzyme(
        self,
        enzyme_id: str,
        enzyme_type: EnzymeType,
        concentration: float,
        ph_optimum: float,
        temperature_optimum: float,
        activity_rate: float,
        shelf_life: int,
        cost: float,
        manufacturer: str,
        production_date: str,
        expiration_date: str
    ) -> bool:
        """Register a new enzyme"""
        if enzyme_id in self.enzymes:
            return False

        self.enzymes[enzyme_id] = EnzymeProperties(
            enzyme_id=enzyme_id,
            enzyme_type=enzyme_type,
            concentration=concentration,
            ph_optimum=ph_optimum,
            temperature_optimum=temperature_optimum,
            activity_rate=activity_rate,
            shelf_life=shelf_life,
            cost=cost,
            manufacturer=manufacturer,
            production_date=production_date,
            expiration_date=expiration_date,
        )

        self._record_transaction("enzyme_registered", enzyme_id)
        return True

    def update_enzyme_status(self, enzyme_id: str, status: EnzymeStatus) -> bool:
        """Update enzyme status"""
        if enzyme_id not in self.enzymes:
            return False

        self.enzymes[enzyme_id].status = status
        self._record_transaction("enzyme_status_updated", enzyme_id)
        return True

    def create_reaction(
        self,
        reaction_id: str,
        enzyme_id: str,
        substrate: str,
        product: str,
        temperature: float = 37.0,
        ph: float = 7.0,
    ) -> bool:
        """Create a new reaction record"""
        if enzyme_id not in self.enzymes:
            return False

        if reaction_id in self.reactions:
            return False

        self.reactions[reaction_id] = ReactionData(
            reaction_id=reaction_id,
            enzyme_id=enzyme_id,
            substrate=substrate,
            product=product,
            start_time=datetime.now().isoformat(),
            temperature=temperature,
            ph=ph,
        )

        self._record_transaction("reaction_created", reaction_id)
        return True

    def complete_reaction(
        self,
        reaction_id: str,
        yield_percentage: float,
        yield_amount: float,
        cost: float,
        success: bool = True,
        notes: str = ""
    ) -> bool:
        """Complete a reaction"""
        if reaction_id not in self.reactions:
            return False

        reaction = self.reactions[reaction_id]
        reaction.end_time = datetime.now().isoformat()
        reaction.yield_percentage = yield_percentage
        reaction.yield_amount = yield_amount
        reaction.cost = cost
        reaction.success = success
        reaction.notes = notes

        self._record_transaction("reaction_completed", reaction_id)
        return True

    def create_batch(
        self,
        batch_id: str,
        enzyme_ids: List[str],
        target_product: str,
    ) -> bool:
        """Create a production batch"""
        if batch_id in self.batches:
            return False

        # Verify all enzymes exist
        for enzyme_id in enzyme_ids:
            if enzyme_id not in self.enzymes:
                return False

        self.batches[batch_id] = ProductionBatch(
            batch_id=batch_id,
            enzyme_ids=enzyme_ids,
            target_product=target_product,
            start_date=datetime.now().isoformat(),
        )

        self._record_transaction("batch_created", batch_id)
        return True

    def add_reaction_to_batch(self, batch_id: str, reaction_id: str) -> bool:
        """Add a reaction to a batch"""
        if batch_id not in self.batches or reaction_id not in self.reactions:
            return False

        batch = self.batches[batch_id]
        reaction = self.reactions[reaction_id]

        batch.reactions.append(reaction)
        batch.total_yield += reaction.yield_amount
        batch.total_cost += reaction.cost

        self._record_transaction("reaction_added_to_batch", batch_id)
        return True

    def complete_batch(self, batch_id: str, quality_score: float) -> bool:
        """Mark batch as complete"""
        if batch_id not in self.batches:
            return False

        batch = self.batches[batch_id]
        batch.status = "completed"
        batch.end_date = datetime.now().isoformat()
        batch.quality_score = quality_score

        self._record_transaction("batch_completed", batch_id)
        return True

    def get_enzyme_info(self, enzyme_id: str) -> Optional[Dict[str, Any]]:
        """Get enzyme information"""
        if enzyme_id not in self.enzymes:
            return None

        enzyme = self.enzymes[enzyme_id]
        return {
            "enzyme_id": enzyme.enzyme_id,
            "type": enzyme.enzyme_type.value,
            "concentration": enzyme.concentration,
            "ph_optimum": enzyme.ph_optimum,
            "temperature_optimum": enzyme.temperature_optimum,
            "activity_rate": enzyme.activity_rate,
            "cost": enzyme.cost,
            "status": enzyme.status.value,
            "manufacturer": enzyme.manufacturer,
        }

    def get_batch_stats(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """Get batch statistics"""
        if batch_id not in self.batches:
            return None

        batch = self.batches[batch_id]
        successful_reactions = sum(1 for r in batch.reactions if r.success)

        return {
            "batch_id": batch.batch_id,
            "status": batch.status,
            "total_reactions": len(batch.reactions),
            "successful_reactions": successful_reactions,
            "total_yield": batch.total_yield,
            "total_cost": batch.total_cost,
            "average_yield": batch.total_yield / len(batch.reactions) if batch.reactions else 0,
            "quality_score": batch.quality_score,
        }

    def _record_transaction(self, action: str, target: str) -> None:
        """Record transaction in history"""
        self.transaction_history.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "target": target,
        })

    def export_batch_data(self, batch_id: str) -> Optional[Dict[str, Any]]:
        """Export batch data for blockchain"""
        if batch_id not in self.batches:
            return None

        batch = self.batches[batch_id]
        return {
            "batch_id": batch.batch_id,
            "target_product": batch.target_product,
            "start_date": batch.start_date,
            "end_date": batch.end_date,
            "total_yield": batch.total_yield,
            "total_cost": batch.total_cost,
            "quality_score": batch.quality_score,
            "reaction_count": len(batch.reactions),
        }
