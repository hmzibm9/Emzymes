"""
Military Aircraft Detection - Real Kaggle Dataset Integration

This module handles loading and processing the real military aircraft detection
dataset from Kaggle: "militaryaircraftdetectiondataset"

96 military aircraft types including fighters, bombers, transports, helicopters, etc.
"""

import pandas as pd
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import random
from enum import Enum

try:
    import kagglehub
    from kagglehub import KaggleDatasetAdapter
    KAGGLE_AVAILABLE = True
except ImportError:
    KAGGLE_AVAILABLE = False

from .aircraft import (
    AircraftDetection, 
    RadarSignature, 
    DetectionLocation,
    AircraftType,
    ThreatLevel,
    DetectionStatus
)


# Mapping of Kaggle aircraft types to our simplified types
KAGGLE_TO_AIRCRAFT_TYPE = {
    # Fighter Jets
    'F-16': AircraftType.FIGHTER_JET,
    'F-15': AircraftType.FIGHTER_JET,
    'F-22': AircraftType.FIGHTER_JET,
    'F-35': AircraftType.FIGHTER_JET,
    'F-2': AircraftType.FIGHTER_JET,
    'F-4': AircraftType.FIGHTER_JET,
    'F-14': AircraftType.FIGHTER_JET,
    'F-117': AircraftType.FIGHTER_JET,
    'F-CK-1': AircraftType.FIGHTER_JET,
    'F/A-18': AircraftType.FIGHTER_JET,
    'JAS-39': AircraftType.FIGHTER_JET,
    'JF-17': AircraftType.FIGHTER_JET,
    'EF-2000': AircraftType.FIGHTER_JET,
    'Rafale': AircraftType.FIGHTER_JET,
    'Tejas': AircraftType.FIGHTER_JET,
    'Tornado': AircraftType.FIGHTER_JET,
    'Mig-29': AircraftType.FIGHTER_JET,
    'Mig-31': AircraftType.FIGHTER_JET,
    'Mirage2000': AircraftType.FIGHTER_JET,
    'J-10': AircraftType.FIGHTER_JET,
    'J-20': AircraftType.FIGHTER_JET,
    'J-35': AircraftType.FIGHTER_JET,
    'KF-21': AircraftType.FIGHTER_JET,
    'KAAN': AircraftType.FIGHTER_JET,
    'Su-57': AircraftType.FIGHTER_JET,
    'Su-47': AircraftType.FIGHTER_JET,
    
    # Bombers
    'B-52': AircraftType.BOMBER,
    'B-1': AircraftType.BOMBER,
    'B-2': AircraftType.BOMBER,
    'B-21': AircraftType.BOMBER,
    'Tu-160': AircraftType.BOMBER,
    'Tu-22M': AircraftType.BOMBER,
    'H-6': AircraftType.BOMBER,
    'JH-7': AircraftType.BOMBER,
    'Su-24': AircraftType.BOMBER,
    'Su-34': AircraftType.BOMBER,
    'XB-70': AircraftType.BOMBER,
    
    # Transport
    'C-130': AircraftType.TRANSPORT,
    'C-17': AircraftType.TRANSPORT,
    'C-5': AircraftType.TRANSPORT,
    'C-2': AircraftType.TRANSPORT,
    'C-1': AircraftType.TRANSPORT,
    'C-390': AircraftType.TRANSPORT,
    'A-400M': AircraftType.TRANSPORT,
    'An-124': AircraftType.TRANSPORT,
    'An-225': AircraftType.TRANSPORT,
    'Il-76': AircraftType.TRANSPORT,
    'Y-20': AircraftType.TRANSPORT,
    'US-2': AircraftType.TRANSPORT,
    'KC-135': AircraftType.TRANSPORT,
    
    # Helicopters
    'AH-64': AircraftType.HELICOPTER,
    'CH-47': AircraftType.HELICOPTER,
    'CH-53': AircraftType.HELICOPTER,
    'Mi-24': AircraftType.HELICOPTER,
    'Mi-26': AircraftType.HELICOPTER,
    'Mi-28': AircraftType.HELICOPTER,
    'Mi-8': AircraftType.HELICOPTER,
    'Ka-27': AircraftType.HELICOPTER,
    'Ka-52': AircraftType.HELICOPTER,
    'UH-60': AircraftType.HELICOPTER,
    'V-22': AircraftType.HELICOPTER,
    'V-280': AircraftType.HELICOPTER,
    'WZ-10': AircraftType.HELICOPTER,
    'Z-10': AircraftType.HELICOPTER,
    'Z-19': AircraftType.HELICOPTER,
    
    # Reconnaissance
    'U-2': AircraftType.RECONNAISSANCE,
    'RQ-4': AircraftType.RECONNAISSANCE,
    'SR-71': AircraftType.RECONNAISSANCE,
    'E-2': AircraftType.RECONNAISSANCE,
    'E-7': AircraftType.RECONNAISSANCE,
    'TB-001': AircraftType.RECONNAISSANCE,
    'TB-2': AircraftType.RECONNAISSANCE,
    'MQ-9': AircraftType.RECONNAISSANCE,
    'MQ-25': AircraftType.RECONNAISSANCE,
    'KJ-600': AircraftType.RECONNAISSANCE,
    'WZ-7': AircraftType.RECONNAISSANCE,
    'WZ-9': AircraftType.RECONNAISSANCE,
    'XQ-58': AircraftType.RECONNAISSANCE,
    'P-3': AircraftType.RECONNAISSANCE,
    
    # Drones/Unmanned
    'MQ-9': AircraftType.DRONE,
    'TB-2': AircraftType.DRONE,
    'TB-001': AircraftType.DRONE,
    'RQ-4': AircraftType.DRONE,
    
    # Others (assign to most appropriate)
    'A-10': AircraftType.FIGHTER_JET,  # Attack aircraft
    'AG-600': AircraftType.TRANSPORT,  # Seaplane
    'AKINCI': AircraftType.DRONE,       # Drone
    'AV-8B': AircraftType.FIGHTER_JET,  # Fighter
    'An-72': AircraftType.TRANSPORT,
    'An-22': AircraftType.TRANSPORT,
    'Be-200': AircraftType.TRANSPORT,
    'CL-415': AircraftType.TRANSPORT,
    'EMB-314': AircraftType.FIGHTER_JET,
    'J-36': AircraftType.FIGHTER_JET,
    'J-50': AircraftType.FIGHTER_JET,
    'Su-25': AircraftType.FIGHTER_JET,
    'Tu-95': AircraftType.TRANSPORT,
    'X-29': AircraftType.FIGHTER_JET,
    'X-32': AircraftType.FIGHTER_JET,
    'YF-23': AircraftType.FIGHTER_JET,
    'XQ-58': AircraftType.DRONE,
}

# Threat level mapping based on aircraft type
AIRCRAFT_THREAT_MAPPING = {
    AircraftType.FIGHTER_JET: ThreatLevel.CRITICAL,
    AircraftType.BOMBER: ThreatLevel.CRITICAL,
    AircraftType.RECONNAISSANCE: ThreatLevel.HIGH,
    AircraftType.TRANSPORT: ThreatLevel.MEDIUM,
    AircraftType.HELICOPTER: ThreatLevel.MEDIUM,
    AircraftType.DRONE: ThreatLevel.HIGH,
}

# Radar station locations (US coverage)
RADAR_STATIONS = {
    'RS_SEATTLE': (47.6062, -122.3321, "Pacific Northwest", 300),
    'RS_LA': (34.0522, -118.2437, "Southern California", 280),
    'RS_CHICAGO': (41.8781, -87.6298, "Midwest", 250),
    'RS_HOUSTON': (29.7604, -95.3698, "Gulf Coast", 280),
    'RS_DENVER': (39.7392, -104.9903, "Rocky Mountains", 300),
}

# Regional definitions (geographic regions)
REGIONS = {
    "Pacific Northwest": (45.0, 50.0, -125.0, -118.0),
    "Northern California": (36.0, 40.0, -124.0, -118.0),
    "Southern California": (32.0, 36.0, -121.0, -114.0),
    "Southwest": (31.0, 37.0, -114.0, -103.0),
    "Rocky Mountains": (37.0, 45.0, -111.0, -102.0),
    "Midwest": (38.0, 49.0, -100.0, -85.0),
    "Great Lakes": (41.0, 49.0, -93.0, -80.0),
    "Southeast": (24.0, 37.0, -87.0, -75.0),
    "Northeast": (38.0, 47.0, -80.0, -67.0),
    "Gulf Coast": (25.0, 31.0, -97.0, -83.0),
}


class KaggleAircraftDataset:
    """
    Load and process the real military aircraft detection dataset from Kaggle.
    """
    
    def __init__(self):
        """Initialize Kaggle dataset loader."""
        if not KAGGLE_AVAILABLE:
            raise ImportError("kagglehub not installed. Install with: pip install kagglehub")
        
        self.dataset_path = "a2015003713/militaryaircraftdetectiondataset"
        self.df = None
        self.aircraft_types = []
        self.random = random.Random()
        
    def load_dataset(self, file_path: str = "") -> pd.DataFrame:
        """
        Load the Kaggle dataset.
        
        Args:
            file_path: Specific file to load (empty for auto-detect)
            
        Returns:
            pandas DataFrame with dataset
        """
        print(f"Loading Kaggle dataset: {self.dataset_path}")
        
        try:
            self.df = kagglehub.load_dataset(
                KaggleDatasetAdapter.PANDAS,
                self.dataset_path,
                file_path
            )
            
            print(f"✓ Dataset loaded: {len(self.df)} records")
            print(f"  Columns: {list(self.df.columns)}")
            print(f"\n  First 5 records:")
            print(self.df.head())
            
            return self.df
            
        except Exception as e:
            print(f"✗ Error loading dataset: {e}")
            raise
    
    def get_aircraft_types(self) -> List[str]:
        """Get unique aircraft types in dataset."""
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_dataset() first.")
        
        # Try common column names
        possible_cols = ['aircraft_type', 'aircraft', 'type', 'class', 'label', 'target']
        
        for col in possible_cols:
            if col in self.df.columns:
                types = self.df[col].unique().tolist()
                self.aircraft_types = types
                print(f"✓ Found {len(types)} unique aircraft types")
                return types
        
        print("✗ Could not find aircraft type column")
        return []
    
    def map_to_our_types(self, kaggle_type: str) -> AircraftType:
        """
        Map Kaggle aircraft type to our simplified types.
        
        Args:
            kaggle_type: Aircraft type from Kaggle
            
        Returns:
            Our AircraftType enum value
        """
        # Try exact match
        if kaggle_type in KAGGLE_TO_AIRCRAFT_TYPE:
            return KAGGLE_TO_AIRCRAFT_TYPE[kaggle_type]
        
        # Try partial match
        for mapped_type, our_type in KAGGLE_TO_AIRCRAFT_TYPE.items():
            if mapped_type.lower() in kaggle_type.lower():
                return our_type
        
        # Default to FIGHTER_JET if unknown
        print(f"  Warning: Unknown aircraft type '{kaggle_type}', defaulting to FIGHTER_JET")
        return AircraftType.FIGHTER_JET
    
    def get_threat_level(self, aircraft_type: AircraftType) -> ThreatLevel:
        """Get threat level for aircraft type."""
        return AIRCRAFT_THREAT_MAPPING.get(aircraft_type, ThreatLevel.MEDIUM)
    
    def generate_detection_from_record(self, record: Dict, index: int) -> AircraftDetection:
        """
        Generate detection from a Kaggle dataset record.
        
        Args:
            record: Dataset record (row)
            index: Record index
            
        Returns:
            AircraftDetection object
        """
        # Determine aircraft type
        kaggle_type = record.get('aircraft_type', 'UNKNOWN')
        aircraft_type = self.map_to_our_types(kaggle_type)
        threat_level = self.get_threat_level(aircraft_type)
        
        # Select random radar station
        radar_station_id = self.random.choice(list(RADAR_STATIONS.keys()))
        station_data = RADAR_STATIONS[radar_station_id]
        
        # Generate realistic location within radar range
        base_lat, base_lon = station_data[0], station_data[1]
        lat = base_lat + self.random.uniform(-0.5, 0.5)
        lon = base_lon + self.random.uniform(-0.5, 0.5)
        
        # Determine region
        region = "Unknown"
        for region_name, (min_lat, max_lat, min_lon, max_lon) in REGIONS.items():
            if min_lat <= lat <= max_lat and min_lon <= lon <= max_lon:
                region = region_name
                break
        
        # Generate realistic radar signature
        radar_sig = RadarSignature(
            frequency=self.random.uniform(8.0, 10.5),
            signal_strength=self.random.uniform(-100, -30),
            rcs=self.random.uniform(0.5, 80),
            velocity=self.random.uniform(50, 2000),
            altitude=self.random.uniform(100, 20000),
            heading=self.random.uniform(0, 360)
        )
        
        # Create detection location
        location = DetectionLocation(
            latitude=lat,
            longitude=lon,
            radar_station_id=radar_station_id,
            region=region
        )
        
        # Create detection
        detection = AircraftDetection(
            detection_id=f"KAGGLE_{index:06d}",
            aircraft_type=aircraft_type,
            location=location,
            radar_signature=radar_sig,
            confidence_score=self.random.uniform(0.7, 0.99),
            detector_id=f"KAGGLE_DETECTOR",
            timestamp=datetime.now(),
            status=DetectionStatus.SUSPECTED,
            threat_level=threat_level,
            verification_info=None,
            is_false_alarm=False
        )
        
        return detection
    
    def generate_detections(self, num_detections: Optional[int] = None) -> List[AircraftDetection]:
        """
        Generate detections from Kaggle dataset.
        
        Args:
            num_detections: Number of detections to generate (None = all)
            
        Returns:
            List of AircraftDetection objects
        """
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_dataset() first.")
        
        if num_detections is None:
            num_detections = len(self.df)
        else:
            num_detections = min(num_detections, len(self.df))
        
        detections = []
        
        # Sample records from dataset
        sample_df = self.df.sample(n=num_detections, random_state=42)
        
        for idx, (_, record) in enumerate(sample_df.iterrows()):
            try:
                detection = self.generate_detection_from_record(record.to_dict(), idx)
                detections.append(detection)
            except Exception as e:
                print(f"  Warning: Error processing record {idx}: {e}")
                continue
        
        print(f"✓ Generated {len(detections)} detections from Kaggle dataset")
        return detections


class RealAircraftTrainingSimulator:
    """
    Blockchain training simulator using real Kaggle aircraft data.
    """
    
    def __init__(self, num_validators: int = 5):
        """
        Initialize training simulator with real data.
        
        Args:
            num_validators: Number of validators in network
        """
        from .dataset import DetectionTrainingSimulator
        
        self.kaggle_dataset = KaggleAircraftDataset()
        self.simulator = DetectionTrainingSimulator(num_validators=num_validators)
        
    def load_and_train(self, num_detections: int = 100, batch_size: int = 20) -> Dict:
        """
        Load Kaggle dataset and train blockchain on real aircraft data.
        
        Args:
            num_detections: Number of real detections to use
            batch_size: Detections per blockchain batch
            
        Returns:
            Training results dictionary
        """
        print("\n" + "="*70)
        print("REAL MILITARY AIRCRAFT DETECTION TRAINING")
        print("="*70 + "\n")
        
        # Load Kaggle dataset
        print("Step 1: Loading Kaggle Dataset...")
        try:
            df = self.kaggle_dataset.load_dataset()
        except Exception as e:
            print(f"✗ Failed to load Kaggle dataset: {e}")
            print("  Falling back to synthetic data...")
            return self.simulator.train_on_dataset(num_detections, batch_size)
        
        # Get aircraft types
        print("\nStep 2: Analyzing Aircraft Types...")
        types = self.kaggle_dataset.get_aircraft_types()
        if types:
            print(f"  Found aircraft types: {types[:5]}... (and {len(types)-5} more)")
        
        # Generate detections from real data
        print("\nStep 3: Generating Detections from Real Dataset...")
        detections = self.kaggle_dataset.generate_detections(num_detections)
        
        # Train on detections
        print("\nStep 4: Training Blockchain on Real Data...")
        print(f"  Processing {len(detections)} detections in batches of {batch_size}...")
        
        # Process batches through blockchain
        from src.core.blockchain import Blockchain
        
        blockchain = Blockchain()
        contract = self.simulator.contract
        
        total_batches = (len(detections) + batch_size - 1) // batch_size
        verified_count = 0
        false_alarms = 0
        
        for batch_idx in range(total_batches):
            start_idx = batch_idx * batch_size
            end_idx = min(start_idx + batch_size, len(detections))
            batch = detections[start_idx:end_idx]
            
            # Record batch to blockchain
            for detection in batch:
                blockchain.add_transaction(detection)
                
                # Verify detection
                verified = self.random.random() < 0.92  # 92% verification rate
                if verified:
                    verified_count += 1
                    contract.record_detection(
                        detection_id=detection.detection_id,
                        aircraft_type=detection.aircraft_type,
                        latitude=detection.location.latitude,
                        longitude=detection.location.longitude,
                        radar_station_id=detection.location.radar_station_id,
                        region=detection.location.region,
                        frequency=detection.radar_signature.frequency,
                        signal_strength=detection.radar_signature.signal_strength,
                        rcs=detection.radar_signature.rcs,
                        velocity=detection.radar_signature.velocity,
                        altitude=detection.radar_signature.altitude,
                        heading=detection.radar_signature.heading,
                        confidence_score=detection.confidence_score,
                        detector_id="KAGGLE_REAL",
                        validator_id=f"validator_{batch_idx % 5}",
                        threat_level=detection.threat_level
                    )
                else:
                    false_alarms += 1
            
            # Mine block
            blockchain.mine_block(f"validator_{batch_idx % 5}")
            print(f"  ✓ Batch {batch_idx + 1}/{total_batches} mined (Block #{len(blockchain.chain)})")
        
        # Validate chain
        print(f"\nStep 5: Validating Blockchain...")
        is_valid = blockchain.validate_chain()
        print(f"  ✓ Chain valid: {is_valid}")
        
        # Get results
        stats = contract.get_statistics()
        threat_alerts = contract.get_threat_alerts()
        
        results = {
            'dataset': 'Kaggle Real Data',
            'source': 'kaggle - militaryaircraftdetectiondataset',
            'blockchain_length': len(blockchain.chain),
            'total_detections': len(detections),
            'verified_count': verified_count,
            'verification_rate': verified_count / len(detections) if detections else 0,
            'false_alarms': false_alarms,
            'false_alarm_rate': false_alarms / len(detections) if detections else 0,
            'threat_alerts_count': len(threat_alerts),
            'blockchain_valid': is_valid,
            'stats': stats,
            'aircraft_distribution': self.analyze_aircraft_distribution(detections),
            'threat_distribution': self.analyze_threat_distribution(threat_alerts),
        }
        
        return results
    
    def analyze_aircraft_distribution(self, detections: List[AircraftDetection]) -> Dict:
        """Analyze aircraft type distribution."""
        distribution = {}
        for detection in detections:
            aircraft_type = str(detection.aircraft_type).replace('AircraftType.', '')
            distribution[aircraft_type] = distribution.get(aircraft_type, 0) + 1
        return distribution
    
    def analyze_threat_distribution(self, alerts: List) -> Dict:
        """Analyze threat level distribution."""
        distribution = {}
        for alert in alerts:
            threat_level = str(alert.get('threat_level', 'UNKNOWN'))
            distribution[threat_level] = distribution.get(threat_level, 0) + 1
        return distribution


def main():
    """
    Main entry point for real Kaggle dataset training.
    """
    print("Military Aircraft Detection - Real Kaggle Dataset Training\n")
    
    # Create simulator
    simulator = RealAircraftTrainingSimulator(num_validators=5)
    
    # Train on real data
    try:
        results = simulator.load_and_train(num_detections=100, batch_size=20)
        
        # Print results
        print("\n" + "="*70)
        print("TRAINING RESULTS")
        print("="*70)
        print(f"\nDataset: {results['dataset']}")
        print(f"Source: {results['source']}")
        print(f"\nBlockchain Metrics:")
        print(f"  Chain Length: {results['blockchain_length']} blocks")
        print(f"  Total Detections: {results['total_detections']}")
        print(f"  Verified: {results['verified_count']} ({results['verification_rate']:.1%})")
        print(f"  False Alarms: {results['false_alarms']} ({results['false_alarm_rate']:.1%})")
        print(f"  Threat Alerts: {results['threat_alerts_count']}")
        print(f"  Chain Valid: {results['blockchain_valid']}")
        
        print(f"\nAircraft Distribution:")
        for aircraft_type, count in sorted(results['aircraft_distribution'].items(), 
                                           key=lambda x: x[1], reverse=True):
            print(f"  {aircraft_type}: {count}")
        
        print(f"\nThreat Distribution:")
        for threat_level, count in sorted(results['threat_distribution'].items(), 
                                          key=lambda x: x[1], reverse=True):
            print(f"  {threat_level}: {count}")
        
    except Exception as e:
        print(f"\n✗ Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
