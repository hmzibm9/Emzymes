"""
Military Aircraft Detection Dataset Loader and Trainer
Generates synthetic military aircraft detection data for blockchain training
"""

import random
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from src.detection.aircraft import (
    AircraftDetection,
    AircraftType,
    DetectionStatus,
    ThreatLevel,
    AircraftDetectionContract,
    DetectionLocation,
    RadarSignature,
)
from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus


class MilitaryAircraftDataset:
    """Generator for military aircraft detection dataset"""

    # Aircraft type characteristics
    AIRCRAFT_SPECS = {
        AircraftType.FIGHTER_JET: {
            "speed_range": (800, 2000),
            "altitude_range": (5000, 15000),
            "rcs_range": (5, 20),
            "frequency_range": (9.0, 10.5),
        },
        AircraftType.TRANSPORT: {
            "speed_range": (400, 900),
            "altitude_range": (8000, 12000),
            "rcs_range": (30, 60),
            "frequency_range": (8.5, 10.0),
        },
        AircraftType.HELICOPTER: {
            "speed_range": (150, 400),
            "altitude_range": (100, 3000),
            "rcs_range": (10, 25),
            "frequency_range": (9.0, 10.0),
        },
        AircraftType.BOMBER: {
            "speed_range": (500, 1000),
            "altitude_range": (10000, 15000),
            "rcs_range": (40, 80),
            "frequency_range": (8.0, 10.0),
        },
        AircraftType.DRONE: {
            "speed_range": (50, 300),
            "altitude_range": (500, 5000),
            "rcs_range": (0.5, 5),
            "frequency_range": (8.5, 10.5),
        },
        AircraftType.RECONNAISSANCE: {
            "speed_range": (600, 1500),
            "altitude_range": (15000, 20000),
            "rcs_range": (15, 40),
            "frequency_range": (9.0, 10.5),
        },
    }

    # Regions for detection
    REGIONS = [
        "Northern Sector",
        "Eastern Sector",
        "Southern Sector",
        "Western Sector",
        "Central Region",
        "Border Zone 1",
        "Border Zone 2",
        "Coastal Area",
        "Mountain Range",
        "Plain Area",
    ]

    # Radar stations
    RADAR_STATIONS = [
        {"id": "RS_001", "lat": 40.7128, "lon": -74.0060, "range": 250},
        {"id": "RS_002", "lat": 34.0522, "lon": -118.2437, "range": 300},
        {"id": "RS_003", "lat": 41.8781, "lon": -87.6298, "range": 250},
        {"id": "RS_004", "lat": 29.7604, "lon": -95.3698, "range": 280},
        {"id": "RS_005", "lat": 47.6062, "lon": -122.3321, "range": 270},
    ]

    def __init__(self, seed: int = 42):
        self.random = random.Random(seed)
        self.dataset: List[AircraftDetection] = []

    def generate_detection(
        self,
        detection_id: str,
        aircraft_type: AircraftType = None,
        threat_level: ThreatLevel = None,
    ) -> Dict:
        """Generate a single detection"""

        if aircraft_type is None:
            # Choose from known aircraft types (exclude UNKNOWN and TRAINING)
            known_types = [
                AircraftType.FIGHTER_JET,
                AircraftType.TRANSPORT,
                AircraftType.HELICOPTER,
                AircraftType.BOMBER,
                AircraftType.DRONE,
                AircraftType.RECONNAISSANCE,
            ]
            aircraft_type = self.random.choice(known_types)

        # Get specs for aircraft type, with fallback to FIGHTER_JET
        specs = self.AIRCRAFT_SPECS.get(aircraft_type, self.AIRCRAFT_SPECS[AircraftType.FIGHTER_JET])

        # Generate radar signature
        velocity = self.random.uniform(*specs["speed_range"])
        altitude = self.random.uniform(*specs["altitude_range"])
        rcs = self.random.uniform(*specs["rcs_range"])
        frequency = self.random.uniform(*specs["frequency_range"])
        heading = self.random.uniform(0, 360)
        signal_strength = self.random.uniform(-100, -30)

        # Generate location
        radar_station = self.random.choice(self.RADAR_STATIONS)
        lat_offset = self.random.uniform(-2, 2)
        lon_offset = self.random.uniform(-2, 2)
        latitude = radar_station["lat"] + lat_offset
        longitude = radar_station["lon"] + lon_offset
        region = self.random.choice(self.REGIONS)

        # Determine threat level based on aircraft type and signature
        if threat_level is None:
            if aircraft_type == AircraftType.FIGHTER_JET:
                threat_level = self.random.choices(
                    [ThreatLevel.CRITICAL, ThreatLevel.HIGH, ThreatLevel.MEDIUM],
                    weights=[0.5, 0.3, 0.2]
                )[0]
            elif aircraft_type == AircraftType.BOMBER:
                threat_level = self.random.choices(
                    [ThreatLevel.HIGH, ThreatLevel.CRITICAL, ThreatLevel.MEDIUM],
                    weights=[0.4, 0.4, 0.2]
                )[0]
            elif aircraft_type == AircraftType.DRONE:
                threat_level = self.random.choices(
                    [ThreatLevel.MEDIUM, ThreatLevel.HIGH, ThreatLevel.LOW],
                    weights=[0.5, 0.3, 0.2]
                )[0]
            else:
                threat_level = self.random.choice(list(ThreatLevel))

        # Confidence score based on signal strength
        confidence = 0.5 + (signal_strength + 100) / 70 * 0.5

        return {
            "detection_id": detection_id,
            "aircraft_type": aircraft_type,
            "latitude": latitude,
            "longitude": longitude,
            "radar_station_id": radar_station["id"],
            "region": region,
            "frequency": frequency,
            "signal_strength": signal_strength,
            "rcs": rcs,
            "velocity": velocity,
            "altitude": altitude,
            "heading": heading,
            "confidence_score": min(1.0, max(0.0, confidence)),
            "threat_level": threat_level,
        }

    def generate_dataset(self, num_samples: int = 100) -> List[Dict]:
        """Generate a dataset of detections"""
        dataset = []

        for i in range(num_samples):
            detection = self.generate_detection(f"DET_{i:05d}")
            dataset.append(detection)

        return dataset


class DetectionTrainingSimulator:
    """Trains military aircraft detection system on blockchain"""

    def __init__(self, num_validators: int = 5):
        self.consensus = PoA2Consensus(max_authorities=num_validators)
        self.blockchain = Blockchain(self.consensus)
        self.detection_contract = AircraftDetectionContract()
        self.validators: Dict[str, str] = {}
        self.dataset_generator = MilitaryAircraftDataset()
        self.training_log: List[Dict] = []

        self._setup_validators(num_validators)
        self._setup_radar_stations()

    def _setup_validators(self, num_validators: int) -> None:
        """Initialize validator nodes"""
        for i in range(num_validators):
            validator_id = f"detection_validator_{i}"
            address = f"0x{i:040x}"
            public_key = f"detection_pk_{i}"

            self.validators[validator_id] = address
            self.consensus.register_authority(validator_id, address, public_key)

        # Create associations
        validator_ids = list(self.validators.keys())
        for i, validator_a in enumerate(validator_ids):
            for j in range(1, min(3, len(validator_ids))):
                validator_b = validator_ids[(i + j) % len(validator_ids)]
                strength = random.uniform(0.6, 0.95)
                self.consensus.create_association(validator_a, validator_b, strength)

        self._log_event("validators_initialized", f"Initialized {num_validators} validators")

    def _setup_radar_stations(self) -> None:
        """Setup radar stations"""
        for station in MilitaryAircraftDataset.RADAR_STATIONS:
            self.detection_contract.register_radar_station(
                station["id"],
                station["lat"],
                station["lon"],
                f"Region_{station['id']}",
                station["range"],
            )

        self._log_event(
            "radar_stations_setup",
            f"Initialized {len(MilitaryAircraftDataset.RADAR_STATIONS)} radar stations"
        )

    def train_on_dataset(
        self,
        num_detections: int = 100,
        batch_size: int = 10,
        verification_rate: float = 0.9
    ) -> None:
        """Train system on aircraft detection dataset"""

        print(f"\n{'='*60}")
        print("MILITARY AIRCRAFT DETECTION TRAINING")
        print(f"{'='*60}\n")

        # Generate dataset
        print(f"Generating {num_detections} detections...")
        detections = self.dataset_generator.generate_dataset(num_detections)

        # Process in batches
        num_batches = (num_detections + batch_size - 1) // batch_size

        for batch_idx in range(num_batches):
            start_idx = batch_idx * batch_size
            end_idx = min(start_idx + batch_size, num_detections)
            batch = detections[start_idx:end_idx]

            validator_id = random.choice(list(self.validators.keys()))
            detector_id = MilitaryAircraftDataset.RADAR_STATIONS[batch_idx % 5]["id"]

            print(f"Processing batch {batch_idx + 1}/{num_batches} ({len(batch)} detections)...")

            # Record detections
            batch_detections = []
            for detection_data in batch:
                detection = self.detection_contract.record_detection(
                    detection_id=detection_data["detection_id"],
                    aircraft_type=detection_data["aircraft_type"],
                    latitude=detection_data["latitude"],
                    longitude=detection_data["longitude"],
                    radar_station_id=detection_data["radar_station_id"],
                    region=detection_data["region"],
                    frequency=detection_data["frequency"],
                    signal_strength=detection_data["signal_strength"],
                    rcs=detection_data["rcs"],
                    velocity=detection_data["velocity"],
                    altitude=detection_data["altitude"],
                    heading=detection_data["heading"],
                    confidence_score=detection_data["confidence_score"],
                    detector_id=detector_id,
                    validator_id=validator_id,
                    threat_level=detection_data["threat_level"],
                    remarks=f"Batch {batch_idx}"
                )

                if detection:
                    batch_detections.append(detection)

                    # Verify some detections
                    if random.random() < verification_rate:
                        is_valid = random.random() > 0.05  # 95% valid
                        verifier_id = random.choice(list(self.validators.keys()))
                        self.detection_contract.verify_detection(
                            detection_data["detection_id"],
                            is_valid,
                            verifier_id,
                            "Verified during training"
                        )

            # Add to blockchain
            report = self.detection_contract.export_detection_report(batch[0]["detection_id"])
            if report:
                self.blockchain.add_transaction(
                    sender=validator_id,
                    recipient="detection_authority",
                    amount=len(batch_detections) * 10.0,
                    enzyme_data={
                        "detection_batch": len(batch_detections),
                        "threat_alerts": len(self.detection_contract.get_threat_alerts()),
                    }
                )

                block = self.blockchain.mine_block(validator_id)
                if block:
                    self.consensus.update_reputation(validator_id, 3.0)
                    print(f"  ✓ Block #{block.index} mined | {len(batch_detections)} detections recorded\n")

        print(f"\n{'='*60}")
        print("TRAINING COMPLETE")
        print(f"{'='*60}\n")

        self.print_summary()

    def print_summary(self) -> None:
        """Print training summary"""
        chain_info = self.blockchain.get_chain_info()
        consensus_stats = self.consensus.get_network_stats()
        detection_stats = self.detection_contract.get_statistics()

        print("BLOCKCHAIN STATUS:")
        print(f"  Chain Length: {chain_info['length']}")
        print(f"  Valid: {chain_info['is_valid']}")
        print(f"  Pending Transactions: {chain_info['pending_transactions']}")

        print("\nCONSENSUS NETWORK:")
        print(f"  Total Validators: {consensus_stats['total_authorities']}")
        print(f"  Active Validators: {consensus_stats['active_authorities']}")
        print(f"  Associations: {consensus_stats['total_associations']}")
        print(f"  Average Reputation: {consensus_stats['average_reputation']:.2f}")

        print("\nDETECTION SYSTEM STATISTICS:")
        print(f"  Total Detections: {detection_stats['total_detections']}")
        print(f"  Verified Detections: {detection_stats['verified_detections']}")
        print(f"  False Alarms: {detection_stats['false_alarms']}")
        print(f"  Verification Rate: {detection_stats['verification_rate']:.1%}")
        print(f"  Active Threat Alerts: {detection_stats['active_threat_alerts']}")
        print(f"  Radar Stations: {detection_stats['radar_stations']}")

        print("\nAIRCRAFT TYPE DISTRIBUTION:")
        for aircraft_type, count in sorted(
            detection_stats['aircraft_types'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  {aircraft_type}: {count}")

        print("\nTHREAT LEVEL DISTRIBUTION:")
        for threat_level, count in sorted(
            detection_stats['threat_levels'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  {threat_level}: {count}")

        print("\nVALIDATOR PERFORMANCE:")
        for validator_id in sorted(self.validators.keys()):
            if validator_id in self.consensus.authorities:
                authority = self.consensus.authorities[validator_id]
                print(f"  {validator_id}: Rep={authority.reputation_score:.2f}, "
                      f"Validations={authority.validation_count}")

    def export_results(self) -> Dict:
        """Export training results"""
        threat_alerts = self.detection_contract.get_threat_alerts()

        return {
            "blockchain": {
                "chain_length": len(self.blockchain.chain),
                "is_valid": self.blockchain.validate_chain(),
                "blocks": [
                    {
                        "index": block.index,
                        "validator": block.validator,
                        "transactions": len(block.transactions),
                    }
                    for block in self.blockchain.chain[:5]
                ]
            },
            "detection_system": {
                "total_detections": len(self.detection_contract.detections),
                "radar_stations": len(self.detection_contract.radar_stations),
                "threat_alerts": len(threat_alerts),
                "events": len(self.detection_contract.events),
            },
            "consensus": self.consensus.get_network_stats(),
            "threat_alerts": threat_alerts[:10],  # Top 10 alerts
        }

    def _log_event(self, event_type: str, message: str) -> None:
        """Log training event"""
        self.training_log.append({
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "message": message,
        })
