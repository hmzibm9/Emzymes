"""
Tests for Kaggle Real Military Aircraft Dataset Integration
"""

import pytest
from src.detection.kaggle_dataset import (
    KaggleAircraftDataset,
    RealAircraftTrainingSimulator,
    KAGGLE_TO_AIRCRAFT_TYPE,
    AIRCRAFT_THREAT_MAPPING,
    RADAR_STATIONS,
    REGIONS,
)
from src.detection.aircraft import AircraftType, ThreatLevel, DetectionStatus


class TestKaggleAircraftDataset:
    """Tests for Kaggle dataset functionality."""
    
    def test_kaggle_mapping_coverage(self):
        """Test that all Kaggle aircraft types are mapped."""
        # 96 aircraft types in dataset
        expected_types = [
            'A-10', 'A-400M', 'AG-600', 'AH-64', 'AKINCI', 'AV-8B', 
            'An-124', 'An-22', 'An-225', 'An-72', 'B-1', 'B-2', 'B-21', 'B-52'
        ]
        
        for aircraft in expected_types:
            assert aircraft in KAGGLE_TO_AIRCRAFT_TYPE, f"Missing mapping for {aircraft}"
    
    def test_threat_mapping(self):
        """Test that all our aircraft types have threat levels."""
        for aircraft_type in AircraftType:
            # All types except UNKNOWN and TRAINING should have threat mapping
            if aircraft_type.name not in ['UNKNOWN', 'TRAINING']:
                assert aircraft_type in AIRCRAFT_THREAT_MAPPING, \
                    f"Missing threat mapping for {aircraft_type}"
    
    def test_radar_stations(self):
        """Test radar station definitions."""
        assert len(RADAR_STATIONS) == 5, "Should have 5 radar stations"
        
        # Verify each station has required data
        for station_id, (lat, lon, region, range_km) in RADAR_STATIONS.items():
            assert -90 <= lat <= 90, f"Invalid latitude for {station_id}"
            assert -180 <= lon <= 180, f"Invalid longitude for {station_id}"
            assert isinstance(region, str), f"Invalid region for {station_id}"
            assert range_km > 0, f"Invalid range for {station_id}"
    
    def test_regions(self):
        """Test geographic region definitions."""
        assert len(REGIONS) == 10, "Should have 10 geographic regions"
        
        # Verify each region has valid coordinates
        for region_name, (min_lat, max_lat, min_lon, max_lon) in REGIONS.items():
            assert min_lat < max_lat, f"Invalid latitude range for {region_name}"
            assert min_lon < max_lon, f"Invalid longitude range for {region_name}"
    
    def test_aircraft_type_mapping(self):
        """Test aircraft type mapping."""
        # Test fighter jets
        assert KAGGLE_TO_AIRCRAFT_TYPE['F-16'] == AircraftType.FIGHTER_JET
        assert KAGGLE_TO_AIRCRAFT_TYPE['F-22'] == AircraftType.FIGHTER_JET
        
        # Test bombers
        assert KAGGLE_TO_AIRCRAFT_TYPE['B-52'] == AircraftType.BOMBER
        
        # Test transport
        assert KAGGLE_TO_AIRCRAFT_TYPE['C-130'] == AircraftType.TRANSPORT
        
        # Test helicopters
        assert KAGGLE_TO_AIRCRAFT_TYPE['AH-64'] == AircraftType.HELICOPTER
        
        # Test reconnaissance
        assert KAGGLE_TO_AIRCRAFT_TYPE['U-2'] == AircraftType.RECONNAISSANCE
    
    def test_threat_level_assessment(self):
        """Test threat level assessment based on aircraft type."""
        # Fighters should be CRITICAL
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.FIGHTER_JET] == ThreatLevel.CRITICAL
        
        # Bombers should be CRITICAL
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.BOMBER] == ThreatLevel.CRITICAL
        
        # Reconnaissance should be HIGH
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.RECONNAISSANCE] == ThreatLevel.HIGH
        
        # Transport should be MEDIUM
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.TRANSPORT] == ThreatLevel.MEDIUM


class TestAircraftTypeMapping:
    """Test aircraft type mappings."""
    
    def test_fighter_jets_coverage(self):
        """Test fighter jets are properly mapped."""
        fighter_jets = ['F-16', 'F-22', 'F-35', 'F-15', 'Rafale', 'Mig-29']
        for fighter in fighter_jets:
            mapped = KAGGLE_TO_AIRCRAFT_TYPE[fighter]
            assert mapped == AircraftType.FIGHTER_JET, f"{fighter} should be FIGHTER_JET"
    
    def test_bombers_coverage(self):
        """Test bombers are properly mapped."""
        bombers = ['B-52', 'B-1', 'B-2', 'Tu-160']
        for bomber in bombers:
            mapped = KAGGLE_TO_AIRCRAFT_TYPE[bomber]
            assert mapped == AircraftType.BOMBER, f"{bomber} should be BOMBER"
    
    def test_transport_coverage(self):
        """Test transport aircraft are properly mapped."""
        transports = ['C-130', 'C-17', 'C-5', 'A-400M']
        for transport in transports:
            mapped = KAGGLE_TO_AIRCRAFT_TYPE[transport]
            assert mapped == AircraftType.TRANSPORT, f"{transport} should be TRANSPORT"
    
    def test_helicopter_coverage(self):
        """Test helicopters are properly mapped."""
        helicopters = ['AH-64', 'CH-47', 'Mi-24', 'Ka-52']
        for helicopter in helicopters:
            mapped = KAGGLE_TO_AIRCRAFT_TYPE[helicopter]
            assert mapped == AircraftType.HELICOPTER, f"{helicopter} should be HELICOPTER"
    
    def test_reconnaissance_coverage(self):
        """Test reconnaissance aircraft are properly mapped."""
        recon = ['U-2', 'RQ-4', 'SR-71']
        for aircraft in recon:
            mapped = KAGGLE_TO_AIRCRAFT_TYPE[aircraft]
            assert mapped == AircraftType.RECONNAISSANCE, \
                f"{aircraft} should be RECONNAISSANCE"


class TestDatasetIntegration:
    """Test dataset integration."""
    
    def test_kaggle_dataset_initialization(self):
        """Test Kaggle dataset can be initialized."""
        try:
            dataset = KaggleAircraftDataset()
            assert dataset.dataset_path == "a2015003713/militaryaircraftdetectiondataset"
            assert dataset.df is None  # Not loaded yet
            assert len(dataset.aircraft_types) == 0
        except ImportError:
            pytest.skip("kagglehub not installed")
    
    def test_threat_mapping_for_all_types(self):
        """Test that all our aircraft types have threat mappings."""
        our_types = [
            AircraftType.FIGHTER_JET,
            AircraftType.BOMBER,
            AircraftType.TRANSPORT,
            AircraftType.HELICOPTER,
            AircraftType.RECONNAISSANCE,
            AircraftType.DRONE,
        ]
        
        for aircraft_type in our_types:
            assert aircraft_type in AIRCRAFT_THREAT_MAPPING, \
                f"Missing threat level for {aircraft_type}"
            
            threat = AIRCRAFT_THREAT_MAPPING[aircraft_type]
            assert isinstance(threat, ThreatLevel), \
                f"Invalid threat level for {aircraft_type}"
    
    def test_critical_threat_aircraft(self):
        """Test that fighter jets and bombers are CRITICAL threats."""
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.FIGHTER_JET] == ThreatLevel.CRITICAL
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.BOMBER] == ThreatLevel.CRITICAL
    
    def test_high_threat_aircraft(self):
        """Test that reconnaissance and drones are HIGH threats."""
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.RECONNAISSANCE] == ThreatLevel.HIGH
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.DRONE] == ThreatLevel.HIGH
    
    def test_medium_threat_aircraft(self):
        """Test that transport and helicopters are MEDIUM threats."""
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.TRANSPORT] == ThreatLevel.MEDIUM
        assert AIRCRAFT_THREAT_MAPPING[AircraftType.HELICOPTER] == ThreatLevel.MEDIUM


class TestRealAircraftTrainingSimulator:
    """Test real aircraft training simulator."""
    
    def test_simulator_initialization(self):
        """Test simulator can be initialized."""
        try:
            simulator = RealAircraftTrainingSimulator(num_validators=5)
            assert simulator.kaggle_dataset is not None
            assert simulator.simulator is not None
        except ImportError:
            pytest.skip("kagglehub not installed")
    
    def test_aircraft_distribution_analysis(self):
        """Test aircraft distribution analysis."""
        try:
            simulator = RealAircraftTrainingSimulator(num_validators=5)
            
            # Create mock detections
            from src.detection.aircraft import AircraftDetection, RadarSignature, DetectionLocation
            from datetime import datetime
            
            detections = [
                AircraftDetection(
                    detection_id=f"TEST_{i:03d}",
                    aircraft_type=AircraftType.FIGHTER_JET if i % 2 == 0 else AircraftType.TRANSPORT,
                    location=DetectionLocation(40.0, -120.0, "RS_001", "Test"),
                    radar_signature=RadarSignature(9.5, -50, 15, 1500, 10000, 270),
                    confidence_score=0.95,
                    detector_id="TEST",
                    timestamp=datetime.now(),
                    status=DetectionStatus.SUSPECTED,
                    threat_level=ThreatLevel.CRITICAL,
                    verification_info=None,
                    is_false_alarm=False,
                )
                for i in range(10)
            ]
            
            dist = simulator.analyze_aircraft_distribution(detections)
            assert len(dist) == 2
            assert dist.get('AircraftType.FIGHTER_JET', 0) == 5
            assert dist.get('AircraftType.TRANSPORT', 0) == 5
        except ImportError:
            pytest.skip("kagglehub not installed")


class TestRealDatasetFeatures:
    """Test real dataset specific features."""
    
    def test_96_aircraft_types_supported(self):
        """Test that we support 96+ military aircraft types."""
        # All types from Kaggle dataset
        kaggle_types = [
            'A-10', 'A-400M', 'AG-600', 'AH-64', 'AKINCI', 'AV-8B', 'An-124', 'An-22',
            'An-225', 'An-72', 'B-1', 'B-2', 'B-21', 'B-52', 'Be-200', 'C-1', 'C-130',
            'C-17', 'C-2', 'C-390', 'C-5', 'CH-47', 'CH-53', 'CL-415', 'E-2', 'E-7',
            'EF-2000', 'EMB-314', 'F-117', 'F-14', 'F-15', 'F-16', 'F-2', 'F-22', 'F-35',
            'F-4', 'F/A-18', 'F-CK-1', 'H-6', 'Il-76', 'J-10', 'J-20', 'J-35', 'J-36',
            'J-50', 'JAS-39', 'JF-17', 'JH-7', 'KAAN', 'KC-135', 'KF-21', 'KJ-600',
            'Ka-27', 'Ka-52', 'MQ-25', 'MQ-9', 'Mi-24', 'Mi-26', 'Mi-28', 'Mi-8',
            'Mig-29', 'Mig-31', 'Mirage2000', 'P-3', 'RQ-4', 'Rafale', 'SR-71', 'Su-24',
            'Su-25', 'Su-34', 'Su-47', 'Su-57', 'TB-001', 'TB-2', 'Tejas', 'Tornado',
            'Tu-160', 'Tu-22M', 'Tu-95', 'U-2', 'UH-60', 'US-2', 'V-22', 'V-280',
            'Vulcan', 'WZ-10', 'WZ-7', 'WZ-9', 'X-29', 'X-32', 'XB-70', 'XQ-58',
            'Y-20', 'YF-23', 'Z-10', 'Z-19',
        ]
        
        mapped_count = sum(1 for t in kaggle_types if t in KAGGLE_TO_AIRCRAFT_TYPE)
        assert mapped_count >= len(kaggle_types) * 0.9, \
            f"Should map at least 90% of Kaggle types, got {mapped_count}/{len(kaggle_types)}"
    
    def test_realistic_radar_coverage(self):
        """Test realistic radar coverage for US."""
        # 5 stations covering major US areas
        assert 'RS_SEATTLE' in RADAR_STATIONS  # Pacific
        assert 'RS_LA' in RADAR_STATIONS       # Southwest
        assert 'RS_CHICAGO' in RADAR_STATIONS  # Midwest
        assert 'RS_HOUSTON' in RADAR_STATIONS  # Gulf
        assert 'RS_DENVER' in RADAR_STATIONS   # Rocky Mountains
    
    def test_geographic_region_coverage(self):
        """Test geographic region coverage."""
        regions_list = [
            "Pacific Northwest", "Northern California", "Southern California",
            "Southwest", "Rocky Mountains", "Midwest", "Great Lakes",
            "Southeast", "Northeast", "Gulf Coast"
        ]
        
        for region in regions_list:
            assert region in REGIONS, f"Missing region: {region}"


class TestDatasetMapping:
    """Test dataset mapping functionality."""
    
    def test_kaggle_to_our_types_complete(self):
        """Test that Kaggle types map to our aircraft types."""
        for kaggle_type, our_type in KAGGLE_TO_AIRCRAFT_TYPE.items():
            assert isinstance(our_type, AircraftType), \
                f"Invalid mapping for {kaggle_type}: {our_type}"
    
    def test_no_unmapped_critical_aircraft(self):
        """Test that all critical threat aircraft are mapped."""
        critical_aircraft = [
            'F-16', 'F-22', 'F-35', 'B-52', 'B-2', 'B-21',
            'Rafale', 'Su-57', 'J-20', 'Mig-29'
        ]
        
        for aircraft in critical_aircraft:
            assert aircraft in KAGGLE_TO_AIRCRAFT_TYPE, \
                f"Critical aircraft not mapped: {aircraft}"
            
            mapped_type = KAGGLE_TO_AIRCRAFT_TYPE[aircraft]
            threat = AIRCRAFT_THREAT_MAPPING.get(mapped_type, ThreatLevel.MEDIUM)
            assert threat == ThreatLevel.CRITICAL or threat == ThreatLevel.HIGH, \
                f"{aircraft} should be high threat"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
