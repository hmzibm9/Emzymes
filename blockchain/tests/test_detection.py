"""
Tests for military aircraft detection system
"""

import pytest
from src.detection.aircraft import (
    AircraftType,
    DetectionStatus,
    ThreatLevel,
    AircraftDetectionContract,
    DetectionLocation,
    RadarSignature,
)
from src.detection.dataset import MilitaryAircraftDataset, DetectionTrainingSimulator


class TestAircraftDetection:
    """Test aircraft detection functionality"""

    def test_register_radar_station(self):
        """Test radar station registration"""
        contract = AircraftDetectionContract()

        result = contract.register_radar_station(
            "RS_001", 40.7128, -74.0060, "Northern Sector", 250
        )

        assert result == True
        assert "RS_001" in contract.radar_stations

    def test_record_detection(self):
        """Test recording a detection"""
        contract = AircraftDetectionContract()
        contract.register_radar_station("RS_001", 40.7128, -74.0060, "Northern", 250)

        detection = contract.record_detection(
            detection_id="DET_001",
            aircraft_type=AircraftType.FIGHTER_JET,
            latitude=40.7128,
            longitude=-74.0060,
            radar_station_id="RS_001",
            region="Northern",
            frequency=9.5,
            signal_strength=-50.0,
            rcs=15.0,
            velocity=1500.0,
            altitude=10000.0,
            heading=270.0,
            confidence_score=0.95,
            detector_id="RS_001",
            validator_id="validator_1",
        )

        assert detection is not None
        assert detection.detection_id == "DET_001"
        assert detection.aircraft_type == AircraftType.FIGHTER_JET

    def test_verify_detection(self):
        """Test verification of detection"""
        contract = AircraftDetectionContract()
        contract.register_radar_station("RS_001", 40.7128, -74.0060, "Northern", 250)

        detection = contract.record_detection(
            detection_id="DET_001",
            aircraft_type=AircraftType.FIGHTER_JET,
            latitude=40.7128,
            longitude=-74.0060,
            radar_station_id="RS_001",
            region="Northern",
            frequency=9.5,
            signal_strength=-50.0,
            rcs=15.0,
            velocity=1500.0,
            altitude=10000.0,
            heading=270.0,
            confidence_score=0.95,
            detector_id="RS_001",
            validator_id="validator_1",
        )

        result = contract.verify_detection("DET_001", True, "verifier_1")
        assert result == True
        assert contract.detections["DET_001"].status == DetectionStatus.VERIFIED

    def test_threat_alert_generation(self):
        """Test threat alert generation"""
        contract = AircraftDetectionContract()
        contract.register_radar_station("RS_001", 40.7128, -74.0060, "Northern", 250)

        detection = contract.record_detection(
            detection_id="DET_001",
            aircraft_type=AircraftType.FIGHTER_JET,
            latitude=40.7128,
            longitude=-74.0060,
            radar_station_id="RS_001",
            region="Northern",
            frequency=9.5,
            signal_strength=-50.0,
            rcs=15.0,
            velocity=1500.0,
            altitude=10000.0,
            heading=270.0,
            confidence_score=0.95,
            detector_id="RS_001",
            validator_id="validator_1",
            threat_level=ThreatLevel.CRITICAL,
        )

        contract.verify_detection("DET_001", True, "verifier_1")

        alerts = contract.get_threat_alerts()
        assert len(alerts) > 0

    def test_get_detections_by_region(self):
        """Test filtering detections by region"""
        contract = AircraftDetectionContract()
        contract.register_radar_station("RS_001", 40.7128, -74.0060, "Northern", 250)

        # Record multiple detections
        for i in range(3):
            contract.record_detection(
                detection_id=f"DET_{i:03d}",
                aircraft_type=AircraftType.FIGHTER_JET,
                latitude=40.7128,
                longitude=-74.0060,
                radar_station_id="RS_001",
                region="Northern",
                frequency=9.5,
                signal_strength=-50.0,
                rcs=15.0,
                velocity=1500.0,
                altitude=10000.0,
                heading=270.0,
                confidence_score=0.95,
                detector_id="RS_001",
                validator_id="validator_1",
            )

        detections = contract.get_detections_by_region("Northern")
        assert len(detections) == 3

    def test_statistics(self):
        """Test statistics generation"""
        contract = AircraftDetectionContract()
        contract.register_radar_station("RS_001", 40.7128, -74.0060, "Northern", 250)

        contract.record_detection(
            detection_id="DET_001",
            aircraft_type=AircraftType.FIGHTER_JET,
            latitude=40.7128,
            longitude=-74.0060,
            radar_station_id="RS_001",
            region="Northern",
            frequency=9.5,
            signal_strength=-50.0,
            rcs=15.0,
            velocity=1500.0,
            altitude=10000.0,
            heading=270.0,
            confidence_score=0.95,
            detector_id="RS_001",
            validator_id="validator_1",
        )

        stats = contract.get_statistics()
        assert stats["total_detections"] == 1
        assert "aircraft_types" in stats
        assert "threat_levels" in stats


class TestAircraftDataset:
    """Test aircraft dataset generation"""

    def test_generate_detection(self):
        """Test single detection generation"""
        dataset = MilitaryAircraftDataset()
        detection = dataset.generate_detection("DET_001")

        assert detection["detection_id"] == "DET_001"
        assert "aircraft_type" in detection
        assert 0 <= detection["confidence_score"] <= 1.0

    def test_generate_dataset(self):
        """Test dataset generation"""
        dataset = MilitaryAircraftDataset()
        samples = dataset.generate_dataset(50)

        assert len(samples) == 50
        for sample in samples:
            assert "detection_id" in sample
            assert "aircraft_type" in sample
            assert 0 <= sample["confidence_score"] <= 1.0

    def test_fighter_jet_characteristics(self):
        """Test fighter jet detection characteristics"""
        dataset = MilitaryAircraftDataset()
        detection = dataset.generate_detection(
            "DET_001",
            aircraft_type=AircraftType.FIGHTER_JET
        )

        specs = dataset.AIRCRAFT_SPECS[AircraftType.FIGHTER_JET]
        assert specs["speed_range"][0] <= detection["velocity"] <= specs["speed_range"][1]
        assert specs["altitude_range"][0] <= detection["altitude"] <= specs["altitude_range"][1]


class TestDetectionTraining:
    """Test detection training simulator"""

    def test_simulator_initialization(self):
        """Test simulator initialization"""
        simulator = DetectionTrainingSimulator(num_validators=3)

        assert len(simulator.validators) == 3
        assert len(simulator.detection_contract.radar_stations) > 0

    def test_train_on_dataset(self):
        """Test training on dataset"""
        simulator = DetectionTrainingSimulator(num_validators=3)
        simulator.train_on_dataset(num_detections=30, batch_size=10)

        # Verify blockchain was created
        assert len(simulator.blockchain.chain) > 1
        assert simulator.blockchain.validate_chain()

        # Verify detections were recorded
        stats = simulator.detection_contract.get_statistics()
        assert stats["total_detections"] == 30


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
