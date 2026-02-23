"""
Performance Metrics and Benchmarking Suite
Comprehensive system performance analysis for Military Aircraft Detection Blockchain
"""

import time
import statistics
import sys
from typing import Dict, List, Tuple
from datetime import datetime

# Add src to path
sys.path.insert(0, '.')

from src.detection.dataset import MilitaryAircraftDataset, DetectionTrainingSimulator
from src.core.blockchain import Blockchain
from src.consensus.poa2 import PoA2Consensus


class PerformanceMetrics:
    """Comprehensive performance benchmarking system"""

    def __init__(self):
        self.results = {}
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def print_header():
        """Print formatted header"""
        print("\n" + "="*80)
        print("MILITARY AIRCRAFT DETECTION SYSTEM - PERFORMANCE METRICS")
        print("="*80)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

    @staticmethod
    def print_section(title: str):
        """Print formatted section title"""
        print(f"\n{title}")
        print("-" * 80)

    # ==================== THROUGHPUT METRICS ====================

    def measure_detection_throughput(self, num_detections: int = 1000) -> Dict:
        """
        Measure detection generation throughput.
        
        Args:
            num_detections: Number of detections to generate
            
        Returns:
            Throughput metrics dictionary
        """
        self.print_section("📊 DETECTION THROUGHPUT")
        
        dataset = MilitaryAircraftDataset()
        
        print(f"Generating {num_detections} detections using dataset generator...")
        start = time.time()
        detections = dataset.generate_dataset(num_detections)
        elapsed = time.time() - start
        
        throughput_detections_per_sec = num_detections / elapsed if elapsed > 0 else 0
        
        print(f"✓ Generated {num_detections} detections in {elapsed:.3f} seconds")
        print(f"  Throughput: {throughput_detections_per_sec:.2f} detections/second")
        print(f"  Average: {(elapsed / num_detections) * 1000:.3f} ms/detection")
        
        return {
            'detections': num_detections,
            'time_seconds': elapsed,
            'throughput_detections_per_sec': throughput_detections_per_sec,
            'avg_time_per_detection_ms': (elapsed / num_detections) * 1000 if num_detections > 0 else 0
        }
    
    def measure_blockchain_throughput(self, num_blocks: int = 10, block_size: int = 20) -> Dict:
        """
        Measure blockchain mining throughput.
        
        Args:
            num_blocks: Number of blocks to mine
            block_size: Transactions per block
            
        Returns:
            Throughput metrics dictionary
        """
        self.print_section("⛓️ BLOCKCHAIN THROUGHPUT")
        
        simulator = DetectionTrainingSimulator(num_validators=5)
        dataset = MilitaryAircraftDataset()
        
        print(f"Mining {num_blocks} blocks ({block_size} detections/block)...")
        
        detections = dataset.generate_dataset(num_blocks * block_size)
        
        start = time.time()
        
        for i, detection_data in enumerate(detections):
            # Record detection through contract
            detection = simulator.detection_contract.record_detection(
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
                detector_id="PERF_DETECTOR",
                validator_id=f"validator_{i % 5}",
                threat_level=detection_data["threat_level"],
                remarks="Performance test"
            )
            
            # Add transaction to blockchain every block_size detections
            if (i + 1) % block_size == 0:
                simulator.blockchain.add_transaction(
                    sender=f"validator_{i % 5}",
                    recipient="detection_authority",
                    amount=float(block_size),
                    enzyme_data={"detections": block_size}
                )
                simulator.blockchain.mine_block(f"validator_{i % 5}")
        
        elapsed = time.time() - start
        
        throughput_blocks_per_sec = num_blocks / elapsed if elapsed > 0 else 0
        throughput_detections_per_sec = (num_blocks * block_size) / elapsed if elapsed > 0 else 0
        
        print(f"✓ Mined {num_blocks} blocks in {elapsed:.3f} seconds")
        print(f"  Block Throughput: {throughput_blocks_per_sec:.4f} blocks/second")
        print(f"  Detection Throughput: {throughput_detections_per_sec:.2f} detections/second")
        print(f"  Average: {(elapsed / num_blocks) * 1000:.3f} ms/block")
        
        return {
            'blocks': num_blocks,
            'detections': num_blocks * block_size,
            'time_seconds': elapsed,
            'throughput_blocks_per_sec': throughput_blocks_per_sec,
            'throughput_detections_per_sec': throughput_detections_per_sec,
            'avg_time_per_block_ms': (elapsed / num_blocks) * 1000 if num_blocks > 0 else 0
        }
    
    # ==================== LATENCY METRICS ====================
    
    def measure_detection_latency(self, num_samples: int = 100) -> Dict:
        """
        Measure detection processing latency with detailed statistics.
        
        Args:
            num_samples: Number of samples to measure
            
        Returns:
            Latency metrics dictionary with p95, p99 percentiles
        """
        self.print_section("⏱️ DETECTION LATENCY")
        
        dataset = MilitaryAircraftDataset()
        latencies = []
        
        print(f"Measuring detection generation latency over {num_samples} samples...\n")
        print(f"{'Sample':<10} {'Time (ms)':<15}")
        print("-" * 25)
        
        for i in range(num_samples):
            start = time.time()
            dataset.generate_detection(f"PERF_DET_{i:05d}")
            latency = (time.time() - start) * 1000  # Convert to ms
            latencies.append(latency)
            
            if i < 10 or i % 10 == 0:
                print(f"{i:<10} {latency:<15.4f}")
        
        avg_latency = statistics.mean(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        std_dev = statistics.stdev(latencies) if len(latencies) > 1 else 0
        
        # Calculate percentiles
        sorted_latencies = sorted(latencies)
        p50 = sorted_latencies[len(sorted_latencies) // 2]
        p95 = sorted_latencies[int(len(sorted_latencies) * 0.95)]
        p99 = sorted_latencies[int(len(sorted_latencies) * 0.99)]
        
        print(f"\n{'Statistic':<20} {'Value (ms)':<15}")
        print("-" * 35)
        print(f"{'Average':<20} {avg_latency:<15.4f}")
        print(f"{'Min':<20} {min_latency:<15.4f}")
        print(f"{'Max':<20} {max_latency:<15.4f}")
        print(f"{'Std Dev':<20} {std_dev:<15.4f}")
        print(f"{'P50 (Median)':<20} {p50:<15.4f}")
        print(f"{'P95':<20} {p95:<15.4f}")
        print(f"{'P99':<20} {p99:<15.4f}")
        
        return {
            'samples': num_samples,
            'avg_latency_ms': avg_latency,
            'min_latency_ms': min_latency,
            'max_latency_ms': max_latency,
            'std_dev_ms': std_dev,
            'p50_ms': p50,
            'p95_ms': p95,
            'p99_ms': p99
        }
    
    def measure_blockchain_latency(self, num_samples: int = 50) -> Dict:
        """
        Measure blockchain block mining latency.
        
        Args:
            num_samples: Number of blocks to mine for latency measurement
            
        Returns:
            Latency metrics dictionary
        """
        self.print_section("⛓️ BLOCKCHAIN MINING LATENCY")
        
        simulator = DetectionTrainingSimulator(num_validators=5)
        dataset = MilitaryAircraftDataset()
        latencies = []
        
        print(f"Mining {num_samples} blocks and measuring latency...\n")
        print(f"{'Block':<10} {'Time (ms)':<15}")
        print("-" * 25)
        
        for i in range(num_samples):
            # Generate transactions
            detections = dataset.generate_dataset(5)
            for j, detection_data in enumerate(detections):
                simulator.detection_contract.record_detection(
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
                    detector_id="PERF_DETECTOR",
                    validator_id=f"validator_{i % 5}",
                    threat_level=detection_data["threat_level"],
                    remarks="Latency test"
                )
            
            # Add transaction and mine block
            simulator.blockchain.add_transaction(
                sender=f"validator_{i % 5}",
                recipient="detection_authority",
                amount=5.0,
                enzyme_data={"detections": 5}
            )
            
            start = time.time()
            simulator.blockchain.mine_block(f"validator_{i % 5}")
            latency = (time.time() - start) * 1000  # Convert to ms
            latencies.append(latency)
            
            if i < 10 or i % 5 == 0:
                print(f"{i:<10} {latency:<15.4f}")
        
        avg_latency = statistics.mean(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        std_dev = statistics.stdev(latencies) if len(latencies) > 1 else 0
        
        sorted_latencies = sorted(latencies)
        p95 = sorted_latencies[int(len(sorted_latencies) * 0.95)]
        
        print(f"\n{'Statistic':<20} {'Value (ms)':<15}")
        print("-" * 35)
        print(f"{'Average':<20} {avg_latency:<15.4f}")
        print(f"{'Min':<20} {min_latency:<15.4f}")
        print(f"{'Max':<20} {max_latency:<15.4f}")
        print(f"{'Std Dev':<20} {std_dev:<15.4f}")
        print(f"{'P95':<20} {p95:<15.4f}")
        
        return {
            'samples': num_samples,
            'avg_latency_ms': avg_latency,
            'min_latency_ms': min_latency,
            'max_latency_ms': max_latency,
            'std_dev_ms': std_dev,
            'p95_ms': p95
        }
    
    # ==================== SCALABILITY METRICS ====================
    
    def measure_scalability(self, max_detections: int = 2000, step: int = 200) -> Dict:
        """
        Measure system scalability with increasing load.
        
        Args:
            max_detections: Maximum detections to test
            step: Increment step for testing
            
        Returns:
            Scalability metrics dictionary
        """
        self.print_section("📈 SCALABILITY METRICS")
        
        dataset = MilitaryAircraftDataset()
        results = {}
        
        print(f"Testing scalability from {step} to {max_detections} detections (step: {step})...\n")
        print(f"{'Detections':<15} {'Time (s)':<15} {'Throughput':<20} {'Latency/det (μs)':<18}")
        print("-" * 70)
        
        for num_detections in range(step, max_detections + 1, step):
            start = time.time()
            detections = dataset.generate_dataset(num_detections)
            elapsed = time.time() - start
            
            throughput = num_detections / elapsed if elapsed > 0 else 0
            latency_per_det = (elapsed / num_detections) * 1_000_000 if num_detections > 0 else 0
            
            results[num_detections] = {
                'time_s': elapsed,
                'throughput': throughput,
                'latency_microseconds': latency_per_det
            }
            
            print(f"{num_detections:<15} {elapsed:<15.4f} {throughput:<20.2f} {latency_per_det:<18.2f}")
        
        # Calculate scalability trend
        sizes = sorted(results.keys())
        times = [results[s]['time_s'] for s in sizes]
        
        # Linear regression to check if it's linear or superlinear
        if len(sizes) > 1:
            x_mean = statistics.mean(sizes)
            y_mean = statistics.mean(times)
            
            numerator = sum((sizes[i] - x_mean) * (times[i] - y_mean) for i in range(len(sizes)))
            denominator = sum((sizes[i] - x_mean) ** 2 for i in range(len(sizes)))
            
            if denominator > 0:
                slope = numerator / denominator
                print(f"\nScalability Analysis:")
                print(f"  Time complexity: O(n^{statistics.mean([t/s for t, s in zip(times, sizes)]):.2f})") 
                if slope < 0.00001:
                    print(f"  Scaling: Excellent (near constant)")
                elif slope < 0.001:
                    print(f"  Scaling: Good (linear)")
                else:
                    print(f"  Scaling: Superlinear (degradation with load)")
        
        return results
    
    def measure_validator_scalability(self, num_detections: int = 500, max_validators: int = 10) -> Dict:
        """
        Measure system performance with increasing number of validators.
        
        Args:
            num_detections: Detections per test
            max_validators: Maximum validators to test
            
        Returns:
            Validator scalability metrics
        """
        self.print_section("👥 VALIDATOR SCALABILITY")
        
        dataset = MilitaryAircraftDataset()
        results = {}
        
        print(f"Testing validator scalability (1 to {max_validators} validators)...\n")
        print(f"{'Validators':<15} {'Time (s)':<15} {'Throughput':<20} {'Block Time (ms)':<18}")
        print("-" * 70)
        
        for num_validators in range(1, max_validators + 1):
            # Setup simulator with validators
            simulator = DetectionTrainingSimulator(num_validators=num_validators)
            
            # Generate test detections
            detections = dataset.generate_dataset(num_detections)
            
            start = time.time()
            
            # Process detections through detection contract and blockchain
            for i, detection_data in enumerate(detections):
                # Record detection
                detection = simulator.detection_contract.record_detection(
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
                    detector_id="PERF_DETECTOR",
                    validator_id=f"validator_{i % num_validators}",
                    threat_level=detection_data["threat_level"],
                    remarks="Scalability test"
                )
                
                # Add transaction for every 5 detections (20 validators typically process 5 at a time)
                if (i + 1) % 5 == 0:
                    simulator.blockchain.add_transaction(
                        sender=f"validator_{i % num_validators}",
                        recipient="detection_authority",
                        amount=5.0,
                        enzyme_data={"detections": 5}
                    )
            
            # Mine final block
            simulator.blockchain.mine_block("validator_0")
            
            elapsed = time.time() - start
            
            throughput = num_detections / elapsed if elapsed > 0 else 0
            block_time = (elapsed / (num_detections / 5)) * 1000 if num_detections > 0 else 0
            
            results[num_validators] = {
                'time_s': elapsed,
                'throughput': throughput,
                'block_time_ms': block_time
            }
            
            print(f"{num_validators:<15} {elapsed:<15.4f} {throughput:<20.2f} {block_time:<18.4f}")
        
        print(f"\nConclusion: System scales {'well' if results[max_validators]['throughput'] > results[1]['throughput'] * 0.8 else 'with degradation'} with validators")
        
        return results
    
    # ==================== ENERGY CONSUMPTION METRICS ====================
    
    def estimate_energy_consumption(self) -> Dict:
        """
        Estimate energy consumption and operational costs.
        
        Returns:
            Energy metrics dictionary
        """
        self.print_section("⚡ ENERGY CONSUMPTION ANALYSIS")
        
        # Estimated power consumption based on blockchain operations
        # These are estimates based on typical crypto mining hardware
        
        # Blockchain hashing: ~1000W for GPU/ASIC mining
        # Detection processing: ~50W for detection ML operations
        # System overhead: ~30W (network, storage, cooling)
        
        print("\nEnergy Consumption Estimates (based on hardware profiles):\n")
        
        # Per operation estimates
        detection_generation_w = 50  # Detection ML inference
        block_mining_w = 1000  # Blockchain hashing
        system_idle_w = 30  # System baseline
        
        # Operational metrics
        detections_per_hour = 1000 * 3600  # 1000 detections/second
        blocks_per_hour = 500  # Assuming 500 blocks per hour
        hours_per_day = 24
        days_per_year = 365
        
        # Calculate daily/yearly consumption
        # Simplified: assume 70% detection, 20% mining, 10% idle
        avg_power = (detection_generation_w * 0.70 + 
                     block_mining_w * 0.15 + 
                     system_idle_w * 0.15)
        
        daily_kwh = (avg_power / 1000) * hours_per_day
        yearly_kwh = daily_kwh * days_per_year
        
        # Cost estimation (average US electricity: $0.10/kWh)
        electricity_cost_per_kwh = 0.10
        yearly_cost = yearly_kwh * electricity_cost_per_kwh
        monthly_cost = yearly_cost / 12
        
        # Carbon footprint (average US grid: 0.4 kg CO2 per kWh)
        kg_co2_per_kwh = 0.4
        yearly_co2_kg = yearly_kwh * kg_co2_per_kwh
        yearly_co2_tons = yearly_co2_kg / 1000
        
        print(f"{'Metric':<30} {'Value':<20} {'Unit':<15}")
        print("-" * 65)
        print(f"{'Average Power Consumption':<30} {avg_power:<20.2f} {'Watts':<15}")
        print(f"{'Daily Consumption':<30} {daily_kwh:<20.2f} {'kWh':<15}")
        print(f"{'Yearly Consumption':<30} {yearly_kwh:<20.2f} {'kWh':<15}")
        print(f"{'Daily Cost':<30} ${daily_kwh * electricity_cost_per_kwh:<20.2f} {'USD':<15}")
        print(f"{'Monthly Cost':<30} ${monthly_cost:<20.2f} {'USD':<15}")
        print(f"{'Yearly Cost':<30} ${yearly_cost:<20.2f} {'USD':<15}")
        print(f"{'Daily CO2 Emissions':<30} {(daily_kwh * kg_co2_per_kwh):<20.2f} {'kg CO2':<15}")
        print(f"{'Yearly CO2 Emissions':<30} {yearly_co2_tons:<20.2f} {'tons CO2':<15}")
        
        print(f"\nOptimization Notes:")
        print(f"  • Switching to renewable energy could reduce costs by 50-70%")
        print(f"  • Using efficient mining hardware could reduce power consumption by 30-40%")
        print(f"  • Load balancing across time zones could optimize off-peak hours")
        
        return {
            'avg_power_w': avg_power,
            'daily_kwh': daily_kwh,
            'yearly_kwh': yearly_kwh,
            'daily_cost_usd': daily_kwh * electricity_cost_per_kwh,
            'monthly_cost_usd': monthly_cost,
            'yearly_cost_usd': yearly_cost,
            'yearly_co2_kg': yearly_co2_kg,
            'yearly_co2_tons': yearly_co2_tons
        }
    
    # ==================== COMPREHENSIVE REPORTING ====================
    
    def generate_comprehensive_report(self) -> Dict:
        """Generate comprehensive performance report"""
        
        self.print_header()
        
        # Measure all metrics
        print("🔄 Running comprehensive performance benchmarks...\n")
        
        try:
            throughput_detection = self.measure_detection_throughput(1000)
            throughput_blockchain = self.measure_blockchain_throughput(10, 20)
            latency_detection = self.measure_detection_latency(100)
            latency_blockchain = self.measure_blockchain_latency(50)
            scalability = self.measure_scalability(2000, 200)
            validator_scalability = self.measure_validator_scalability(500, 10)
            energy = self.estimate_energy_consumption()
            
            # Compile results
            self.results = {
                'timestamp': self.timestamp,
                'throughput': {
                    'detection': throughput_detection,
                    'blockchain': throughput_blockchain
                },
                'latency': {
                    'detection': latency_detection,
                    'blockchain': latency_blockchain
                },
                'scalability': {
                    'load': scalability,
                    'validators': validator_scalability
                },
                'energy': energy
            }
            
            return self.results
            
        except Exception as e:
            print(f"\n❌ Error during benchmarking: {str(e)}")
            import traceback
            traceback.print_exc()
            return {}
    
    def print_summary(self):
        """Print performance summary"""
        self.print_section("📋 PERFORMANCE SUMMARY")
        
        if not self.results:
            print("No results available. Run generate_comprehensive_report() first.")
            return
        
        throughput_data = self.results.get('throughput', {})
        latency_data = self.results.get('latency', {})
        energy_data = self.results.get('energy', {})
        
        print("\n🔹 DETECTION THROUGHPUT")
        if 'detection' in throughput_data:
            d = throughput_data['detection']
            print(f"   • {d.get('throughput_detections_per_sec', 0):.2f} detections/sec")
            print(f"   • {d.get('avg_time_per_detection_ms', 0):.4f} ms per detection")
        
        print("\n🔹 BLOCKCHAIN THROUGHPUT")
        if 'blockchain' in throughput_data:
            d = throughput_data['blockchain']
            print(f"   • {d.get('throughput_blocks_per_sec', 0):.4f} blocks/sec")
            print(f"   • {d.get('throughput_detections_per_sec', 0):.2f} detections/sec")
            print(f"   • {d.get('avg_time_per_block_ms', 0):.2f} ms per block")
        
        print("\n🔹 DETECTION LATENCY")
        if 'detection' in latency_data:
            d = latency_data['detection']
            print(f"   • Average: {d.get('avg_latency_ms', 0):.4f} ms")
            print(f"   • P95: {d.get('p95_ms', 0):.4f} ms")
            print(f"   • P99: {d.get('p99_ms', 0):.4f} ms")
        
        print("\n🔹 BLOCKCHAIN LATENCY")
        if 'blockchain' in latency_data:
            d = latency_data['blockchain']
            print(f"   • Average: {d.get('avg_latency_ms', 0):.4f} ms")
            print(f"   • P95: {d.get('p95_ms', 0):.4f} ms")
        
        print("\n🔹 ENERGY METRICS (Annual)")
        if energy_data:
            print(f"   • Power: {energy_data.get('avg_power_w', 0):.2f} W")
            print(f"   • Consumption: {energy_data.get('yearly_kwh', 0):.2f} kWh")
            print(f"   • Cost: ${energy_data.get('yearly_cost_usd', 0):.2f}")
            print(f"   • CO2: {energy_data.get('yearly_co2_tons', 0):.2f} tons")
        
        print("\n" + "="*80)


def main():
    """Main execution"""
    metrics = PerformanceMetrics()
    
    try:
        results = metrics.generate_comprehensive_report()
        metrics.print_summary()
        
        print("\n✅ Performance benchmarking completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Benchmarking failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
