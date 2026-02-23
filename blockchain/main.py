"""
Main entry point for the Enzyme Blockchain System
"""

from src.training import BlockchainSimulator
import json


def main():
    """Run the blockchain training simulation"""
    
    # Create simulator with 5 validators
    simulator = BlockchainSimulator(num_validators=5)
    
    # Run training with 10 batch productions
    simulator.run_training_simulation(num_batches=10)
    
    # Export results
    results = simulator.export_results()
    
    print("\n" + "="*60)
    print("EXPORTED RESULTS:")
    print("="*60)
    print(json.dumps(results, indent=2))
    
    # Print validator earnings
    print("\n" + "="*60)
    print("VALIDATOR EARNINGS:")
    print("="*60)
    earnings = simulator.get_validator_earnings()
    for validator_id, amount in earnings.items():
        print(f"  {validator_id}: ${amount:.2f}")
    
    print("\n✓ Simulation completed successfully!")


if __name__ == "__main__":
    main()
