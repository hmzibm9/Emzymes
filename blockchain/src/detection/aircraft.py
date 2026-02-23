"""
Military Aircraft Detection System
Tracks and records aircraft detections on blockchain
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum


class AircraftType(Enum):
    """Military aircraft types"""
    FIGHTER_JET = "fighter_jet"
    TRANSPORT = "transport"
    HELICOPTER = "helicopter"
    BOMBER = "bomber"
    DRONE = "drone"
    RECONNAISSANCE = "reconnaissance"
    TRAINING = "training"
    UNKNOWN = "unknown"


class DetectionStatus(Enum):
    """Status of detection"""
    CONFIRMED = "confirmed"
    SUSPECTED = "suspected"
    VERIFIED = "verified"
    FALSE_ALARM = "false_alarm"
    UNVERIFIED = "unverified"


class ThreatLevel(Enum):
    """Threat assessment levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


@dataclass
class RadarSignature:
    """Radar signature of detected aircraft"""
    frequency: float          # GHz
    signal_strength: float    # dBm
    rcs: float               # Radar Cross Section in m²
    velocity: float          # km/h
    altitude: float          # meters
    heading: float           # degrees (0-360)


@dataclass
class DetectionLocation:
    """Location of detection"""
    latitude: float
    longitude: float
    radar_station_id: str
    region: str


@dataclass
class AircraftDetection:
    """Aircraft detection record"""
    detection_id: str
    timestamp: str
    aircraft_type: AircraftType
    location: DetectionLocation
    radar_signature: RadarSignature
    status: DetectionStatus
    threat_level: ThreatLevel
    confidence_score: float  # 0-1
    detector_id: str         # Radar station or sensor
    validator_id: str        # Who verified this
    remarks: str = ""
    verification_count: int = 0
    false_alarm_count: int = 0

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "detection_id": self.detection_id,
            "timestamp": self.timestamp,
            "aircraft_type": self.aircraft_type.value,
            "location": {
                "latitude": self.location.latitude,
                "longitude": self.location.longitude,
                "radar_station_id": self.location.radar_station_id,
                "region": self.location.region,
            },
            "radar_signature": {
                "frequency": self.radar_signature.frequency,
                "signal_strength": self.radar_signature.signal_strength,
                "rcs": self.radar_signature.rcs,
                "velocity": self.radar_signature.velocity,
                "altitude": self.radar_signature.altitude,
                "heading": self.radar_signature.heading,
            },
            "status": self.status.value,
            "threat_level": self.threat_level.value,
            "confidence_score": self.confidence_score,
            "detector_id": self.detector_id,
            "validator_id": self.validator_id,
            "verification_count": self.verification_count,
            "false_alarm_count": self.false_alarm_count,
        }


@dataclass
class DetectionEvent:
    """Event generated from detection"""
    event_id: str
    detection_id: str
    event_type: str          # "detection", "verification", "threat_alert"
    timestamp: str
    source: str
    message: str
    severity: str


class AircraftDetectionContract:
    """Smart contract for aircraft detection tracking"""

    def __init__(self):
        self.detections: Dict[str, AircraftDetection] = {}
        self.events: List[DetectionEvent] = []
        self.radar_stations: Dict[str, Dict] = {}
        self.threat_alerts: List[Dict] = []
        self.transaction_log: List[Dict] = []

    def register_radar_station(
        self,
        station_id: str,
        location_latitude: float,
        location_longitude: float,
        region: str,
        detection_range: float
    ) -> bool:
        """Register a radar station"""
        if station_id in self.radar_stations:
            return False

        self.radar_stations[station_id] = {
            "station_id": station_id,
            "latitude": location_latitude,
            "longitude": location_longitude,
            "region": region,
            "detection_range": detection_range,
            "registration_date": datetime.now().isoformat(),
            "detection_count": 0,
            "active": True,
        }

        self._log_transaction("radar_station_registered", station_id)
        return True

    def record_detection(
        self,
        detection_id: str,
        aircraft_type: AircraftType,
        latitude: float,
        longitude: float,
        radar_station_id: str,
        region: str,
        frequency: float,
        signal_strength: float,
        rcs: float,
        velocity: float,
        altitude: float,
        heading: float,
        confidence_score: float,
        detector_id: str,
        validator_id: str,
        threat_level: ThreatLevel = ThreatLevel.MEDIUM,
        remarks: str = ""
    ) -> Optional[AircraftDetection]:
        """Record a new aircraft detection"""

        # Validate inputs
        if not (0 <= confidence_score <= 1.0):
            return None

        if detection_id in self.detections:
            return None

        if radar_station_id not in self.radar_stations:
            return None

        # Create detection record
        detection = AircraftDetection(
            detection_id=detection_id,
            timestamp=datetime.now().isoformat(),
            aircraft_type=aircraft_type,
            location=DetectionLocation(
                latitude=latitude,
                longitude=longitude,
                radar_station_id=radar_station_id,
                region=region,
            ),
            radar_signature=RadarSignature(
                frequency=frequency,
                signal_strength=signal_strength,
                rcs=rcs,
                velocity=velocity,
                altitude=altitude,
                heading=heading,
            ),
            status=DetectionStatus.SUSPECTED,
            threat_level=threat_level,
            confidence_score=confidence_score,
            detector_id=detector_id,
            validator_id=validator_id,
            remarks=remarks,
        )

        self.detections[detection_id] = detection

        # Update radar station
        self.radar_stations[radar_station_id]["detection_count"] += 1

        # Generate detection event
        event = DetectionEvent(
            event_id=f"evt_{detection_id}",
            detection_id=detection_id,
            event_type="detection",
            timestamp=datetime.now().isoformat(),
            source=radar_station_id,
            message=f"Aircraft detected: {aircraft_type.value} at {region}",
            severity="info"
        )
        self.events.append(event)

        self._log_transaction("detection_recorded", detection_id)
        return detection

    def verify_detection(
        self,
        detection_id: str,
        verified: bool,
        verifier_id: str,
        verification_notes: str = ""
    ) -> bool:
        """Verify a detection"""
        if detection_id not in self.detections:
            return False

        detection = self.detections[detection_id]

        if verified:
            detection.status = DetectionStatus.VERIFIED
            detection.verification_count += 1

            # Check threat level
            if detection.threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
                self._generate_threat_alert(detection_id, detection)
        else:
            detection.status = DetectionStatus.FALSE_ALARM
            detection.false_alarm_count += 1

        # Generate verification event
        event = DetectionEvent(
            event_id=f"evt_verify_{detection_id}",
            detection_id=detection_id,
            event_type="verification",
            timestamp=datetime.now().isoformat(),
            source=verifier_id,
            message=f"Detection verified: {verified}",
            severity="info"
        )
        self.events.append(event)

        self._log_transaction("detection_verified", detection_id)
        return True

    def _generate_threat_alert(self, detection_id: str, detection: AircraftDetection) -> None:
        """Generate threat alert for high/critical threats"""
        alert = {
            "alert_id": f"alert_{detection_id}",
            "detection_id": detection_id,
            "timestamp": datetime.now().isoformat(),
            "threat_level": detection.threat_level.value,
            "aircraft_type": detection.aircraft_type.value,
            "location": {
                "latitude": detection.location.latitude,
                "longitude": detection.location.longitude,
                "region": detection.location.region,
            },
            "velocity": detection.radar_signature.velocity,
            "altitude": detection.radar_signature.altitude,
            "heading": detection.radar_signature.heading,
            "status": "active",
        }
        self.threat_alerts.append(alert)

        # Generate threat event
        event = DetectionEvent(
            event_id=f"evt_threat_{detection_id}",
            detection_id=detection_id,
            event_type="threat_alert",
            timestamp=datetime.now().isoformat(),
            source="threat_system",
            message=f"THREAT ALERT: {detection.threat_level.value} threat detected",
            severity="critical" if detection.threat_level == ThreatLevel.CRITICAL else "high"
        )
        self.events.append(event)

    def get_detection(self, detection_id: str) -> Optional[Dict]:
        """Get detection record"""
        if detection_id not in self.detections:
            return None
        return self.detections[detection_id].to_dict()

    def get_detections_by_region(self, region: str) -> List[Dict]:
        """Get detections by region"""
        return [
            detection.to_dict()
            for detection in self.detections.values()
            if detection.location.region == region
        ]

    def get_detections_by_aircraft_type(self, aircraft_type: AircraftType) -> List[Dict]:
        """Get detections by aircraft type"""
        return [
            detection.to_dict()
            for detection in self.detections.values()
            if detection.aircraft_type == aircraft_type
        ]

    def get_threat_alerts(self) -> List[Dict]:
        """Get active threat alerts"""
        return [alert for alert in self.threat_alerts if alert["status"] == "active"]

    def get_statistics(self) -> Dict:
        """Get detection statistics"""
        total_detections = len(self.detections)
        verified_detections = sum(
            1 for d in self.detections.values()
            if d.status == DetectionStatus.VERIFIED
        )
        false_alarms = sum(
            1 for d in self.detections.values()
            if d.status == DetectionStatus.FALSE_ALARM
        )

        aircraft_types = {}
        for detection in self.detections.values():
            atype = detection.aircraft_type.value
            aircraft_types[atype] = aircraft_types.get(atype, 0) + 1

        threat_levels = {}
        for detection in self.detections.values():
            tlevel = detection.threat_level.value
            threat_levels[tlevel] = threat_levels.get(tlevel, 0) + 1

        return {
            "total_detections": total_detections,
            "verified_detections": verified_detections,
            "false_alarms": false_alarms,
            "verification_rate": verified_detections / total_detections if total_detections > 0 else 0,
            "false_alarm_rate": false_alarms / total_detections if total_detections > 0 else 0,
            "aircraft_types": aircraft_types,
            "threat_levels": threat_levels,
            "active_threat_alerts": len(self.get_threat_alerts()),
            "radar_stations": len(self.radar_stations),
            "total_events": len(self.events),
        }

    def _log_transaction(self, action: str, target: str) -> None:
        """Log transaction"""
        self.transaction_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "target": target,
        })

    def export_detection_report(self, detection_id: str) -> Optional[Dict]:
        """Export detection report for blockchain"""
        if detection_id not in self.detections:
            return None

        detection = self.detections[detection_id]
        return {
            "detection_data": detection.to_dict(),
            "threat_alerts": [
                alert for alert in self.threat_alerts
                if alert["detection_id"] == detection_id
            ],
            "events": [
                {
                    "event_id": e.event_id,
                    "event_type": e.event_type,
                    "timestamp": e.timestamp,
                    "message": e.message,
                }
                for e in self.events
                if e.detection_id == detection_id
            ],
        }
