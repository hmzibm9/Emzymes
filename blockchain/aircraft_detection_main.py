"""
Military Aircraft Detection Training on Blockchain
Main entry point for training the detection system
"""

from src.detection.dataset import DetectionTrainingSimulator
import json


def main():
    """Run military aircraft detection training"""

    print("\n" + "="*70)
    print("MILITARY AIRCRAFT DETECTION SYSTEM")
    print("Blockchain-Based Training")
    print("="*70 + "\n")

    # Create simulator with 5 validators
    simulator = DetectionTrainingSimulator(num_validators=5)

    # Train on 200 aircraft detections in batches of 20
    simulator.train_on_dataset(
        num_detections=200,
        batch_size=20,
        verification_rate=0.92
    )

    # Export results
    results = simulator.export_results()

    print("\n" + "="*70)
    print("TRAINING RESULTS")
    print("="*70 + "\n")
    print(json.dumps(results, indent=2))

    # Get threat alerts
    print("\n" + "="*70)
    print("ACTIVE THREAT ALERTS")
    print("="*70 + "\n")
    threat_alerts = simulator.detection_contract.get_threat_alerts()
    if threat_alerts:
        for alert in threat_alerts[:5]:  # Show top 5
            print(f"\nAlert ID: {alert['alert_id']}")
            print(f"  Aircraft: {alert['aircraft_type']}")
            print(f"  Threat Level: {alert['threat_level'].upper()}")
            print(f"  Location: ({alert['location']['latitude']:.2f}, "
                  f"{alert['location']['longitude']:.2f})")
            print(f"  Region: {alert['location']['region']}")
            print(f"  Velocity: {alert['velocity']:.1f} km/h")
            print(f"  Altitude: {alert['altitude']:.0f} m")
            print(f"  Heading: {alert['heading']:.1f}°")
    else:
        print("No active threat alerts")

    print("\n" + "="*70)
    print("DETECTION STATISTICS")
    print("="*70 + "\n")
    stats = simulator.detection_contract.get_statistics()
    print(f"Total Detections: {stats['total_detections']}")
    print(f"Verified: {stats['verified_detections']} ({stats['verification_rate']:.1%})")
    print(f"False Alarms: {stats['false_alarms']} ({stats['false_alarm_rate']:.1%})")
    print(f"Critical Threat Count: {stats['threat_levels'].get('critical', 0)}")
    print(f"High Threat Count: {stats['threat_levels'].get('high', 0)}")

    print("\n✓ Military aircraft detection training completed successfully!")


if __name__ == "__main__":
    main()
