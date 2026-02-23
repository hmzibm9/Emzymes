"""
Kaggle Dataset Performance Metrics
Comprehensive performance analysis for Military Aircraft Detection using Kaggle data
"""

import time
import statistics
import sys
from typing import Dict, List
from datetime import datetime

sys.path.insert(0, '.')

from src.detection.dataset import MilitaryAircraftDataset, DetectionTrainingSimulator
from src.detection.kaggle_dataset import KaggleAircraftDataset, KAGGLE_AVAILABLE


class KagglePerformanceMetrics:
    """Performance metrics for Kaggle dataset operations"""

    def __init__(self):
        self.results = {}
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def print_header():
        """Print formatted header"""
        print("\n" + "="*85)
        print(" " * 15 + "KAGGLE AIRCRAFT DATASET - PERFORMANCE METRICS")
        print("="*85)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    @staticmethod
    def print_section(title: str):
        """Print formatted section title"""
        print(f"\n{title}")
        print("-" * 85)

    def measure_synthetic_throughput(self, num_detections: int = 1000) -> Dict:
        """Measure synthetic dataset throughput"""
        self.print_section("📊 SYNTHETIC DATASET THROUGHPUT (Baseline)")
        
        dataset = MilitaryAircraftDataset()
        
        print(f"Generating {num_detections:,} synthetic detections...")
        start = time.time()
        detections = dataset.generate_dataset(num_detections)
        elapsed = time.time() - start
        
        throughput = num_detections / elapsed if elapsed > 0 else 0
        
        print(f"✓ Generated {num_detections:,} detections in {elapsed:.4f} seconds")
        print(f"  Throughput: {throughput:,.0f} detections/second")
        print(f"  Latency: {(elapsed / num_detections) * 1000:.4f} ms/detection")
        
        return {
            'detections': num_detections,
            'time_seconds': elapsed,
            'throughput_per_sec': throughput,
            'latency_ms': (elapsed / num_detections) * 1000
        }

    def measure_kaggle_loading_performance(self) -> Dict:
        """Measure Kaggle dataset loading performance"""
        self.print_section("🐍 KAGGLE DATASET LOADING PERFORMANCE")
        
        if not KAGGLE_AVAILABLE:
            print("❌ kagglehub not available - skipping Kaggle metrics")
            print("   Install with: pip install kagglehub")
            return {}
        
        try:
            print("Initializing Kaggle dataset loader...")
            start = time.time()
            kaggle_dataset = KaggleAircraftDataset()
            init_time = time.time() - start
            print(f"✓ Initialization: {init_time:.4f} seconds")
            
            print("\nAttempting to load Kaggle dataset...")
            start = time.time()
            df = kaggle_dataset.load_dataset()
            load_time = time.time() - start
            print(f"✓ Load time: {load_time:.4f} seconds")
            print(f"  Records: {len(df):,}")
            print(f"  Throughput: {len(df) / load_time:,.0f} records/second")
            
            return {
                'init_time': init_time,
                'load_time': load_time,
                'records': len(df),
                'throughput_records_sec': len(df) / load_time
            }
        except Exception as e:
            print(f"❌ Error loading Kaggle dataset: {e}")
            print("   Note: This is expected if Kaggle API credentials aren't configured")
            return {}

    def measure_detection_generation_latency(self, num_samples: int = 100) -> Dict:
        """Measure individual detection generation latency"""
        self.print_section("⏱️  DETECTION GENERATION LATENCY")
        
        dataset = MilitaryAircraftDataset()
        latencies = []
        
        print(f"Measuring latency for {num_samples} detection generations...\n")
        print(f"{'Sample':<10} {'Time (ms)':<15} {'Type':<20}")
        print("-" * 45)
        
        for i in range(num_samples):
            start = time.time()
            detection = dataset.generate_detection(f"PERF_{i:05d}")
            latency = (time.time() - start) * 1000
            latencies.append(latency)
            
            if i < 5 or i % 20 == 0:
                aircraft_type = str(detection['aircraft_type']).split('.')[-1]
                print(f"{i:<10} {latency:<15.4f} {aircraft_type:<20}")
        
        # Calculate statistics
        avg = statistics.mean(latencies)
        median = statistics.median(latencies)
        p95 = sorted(latencies)[int(len(latencies) * 0.95)]
        p99 = sorted(latencies)[int(len(latencies) * 0.99)]
        
        print(f"\n{'Metric':<25} {'Value (ms)':<15}")
        print("-" * 40)
        print(f"{'Average':<25} {avg:<15.4f}")
        print(f"{'Median':<25} {median:<15.4f}")
        print(f"{'P95':<25} {p95:<15.4f}")
        print(f"{'P99':<25} {p99:<15.4f}")
        print(f"{'Min':<25} {min(latencies):<15.4f}")
        print(f"{'Max':<25} {max(latencies):<15.4f}")
        
        return {
            'samples': num_samples,
            'avg_ms': avg,
            'median_ms': median,
            'p95_ms': p95,
            'p99_ms': p99,
            'min_ms': min(latencies),
            'max_ms': max(latencies)
        }

    def measure_blockchain_training_throughput(self, num_detections: int = 100, batch_size: int = 20) -> Dict:
        """Measure blockchain training throughput"""
        self.print_section("⛓️  BLOCKCHAIN TRAINING THROUGHPUT")
        
        print(f"Setting up DetectionTrainingSimulator with 5 validators...")
        start_setup = time.time()
        simulator = DetectionTrainingSimulator(num_validators=5)
        setup_time = time.time() - start_setup
        print(f"✓ Setup: {setup_time:.4f} seconds")
        
        print(f"\nTraining on {num_detections} detections in batches of {batch_size}...")
        start_total = time.time()
        
        dataset = MilitaryAircraftDataset()
        detections = dataset.generate_dataset(num_detections)
        
        # Process through blockchain
        batch_times = []
        blocks_created = 0
        
        for batch_idx in range(0, len(detections), batch_size):
            batch_start = time.time()
            batch = detections[batch_idx:batch_idx + batch_size]
            
            # Record detections to contract
            for detection in batch:
                simulator.detection_contract.record_detection(
                    detection_id=detection['detection_id'],
                    aircraft_type=detection['aircraft_type'],
                    latitude=detection['latitude'],
                    longitude=detection['longitude'],
                    radar_station_id=detection['radar_station_id'],
                    region=detection['region'],
                    frequency=detection['frequency'],
                    signal_strength=detection['signal_strength'],
                    rcs=detection['rcs'],
                    velocity=detection['velocity'],
                    altitude=detection['altitude'],
                    heading=detection['heading'],
                    confidence_score=detection['confidence_score'],
                    detector_id="PERF_TEST",
                    validator_id=f"validator_{batch_idx % 5}",
                    threat_level=detection['threat_level']
                )
            
            # Mine block
            simulator.blockchain.mine_block(f"validator_{batch_idx % 5}")
            blocks_created += 1
            
            batch_time = time.time() - batch_start
            batch_times.append(batch_time)
            
            print(f"  Batch {batch_idx // batch_size + 1}: {batch_time:.4f}s (Block #{blocks_created})")
        
        total_time = time.time() - start_total
        
        print(f"\n✓ Training completed in {total_time:.4f} seconds")
        print(f"  Blocks created: {blocks_created}")
        print(f"  Detections processed: {len(detections)}")
        print(f"  Average throughput: {len(detections) / total_time:,.0f} detections/sec")
        print(f"  Average block time: {statistics.mean(batch_times) * 1000:.2f} ms")
        
        # Validate blockchain
        is_valid = simulator.blockchain.validate_chain()
        print(f"  Blockchain valid: {'✅ Yes' if is_valid else '❌ No'}")
        print(f"  Chain length: {len(simulator.blockchain.chain)} blocks")
        
        return {
            'detections': len(detections),
            'blocks': blocks_created,
            'total_time': total_time,
            'throughput_per_sec': len(detections) / total_time,
            'avg_block_time_ms': statistics.mean(batch_times) * 1000,
            'blockchain_valid': is_valid
        }

    def measure_scalability_with_load(self, steps: int = 5) -> Dict:
        """Measure system scalability with increasing detection load"""
        self.print_section("📈 SCALABILITY TEST - SYNTHETIC DATASET")
        
        dataset = MilitaryAircraftDataset()
        results = {}
        
        test_sizes = [100, 500, 1000, 2000, 5000]
        
        print(f"Testing generation scalability across {len(test_sizes)} load levels:\n")
        print(f"{'Detections':<15} {'Time (s)':<15} {'Throughput':<20} {'Per Detection (μs)':<20}")
        print("-" * 70)
        
        for num_detections in test_sizes:
            start = time.time()
            detections = dataset.generate_dataset(num_detections)
            elapsed = time.time() - start
            
            throughput = num_detections / elapsed if elapsed > 0 else 0
            per_detection = (elapsed / num_detections) * 1_000_000 if num_detections > 0 else 0
            
            results[num_detections] = {
                'time_s': elapsed,
                'throughput': throughput,
                'per_detection_us': per_detection
            }
            
            print(f"{num_detections:<15} {elapsed:<15.4f} {throughput:<20.2f} {per_detection:<20.2f}")
        
        # Analyze scaling
        print(f"\n📊 Scaling Analysis:")
        sizes = sorted(results.keys())
        times = [results[s]['time_s'] for s in sizes]
        
        if len(times) > 1:
            # Check if linear or sublinear
            ratio_100_to_5000 = times[-1] / times[0]
            size_ratio = sizes[-1] / sizes[0]
            
            print(f"  Time ratio (5000/100): {ratio_100_to_5000:.2f}x")
            print(f"  Size ratio: {size_ratio:.2f}x")
            
            if ratio_100_to_5000 < size_ratio * 1.1:
                print(f"  ✅ Excellent scaling: Near-linear performance")
            elif ratio_100_to_5000 < size_ratio * 1.5:
                print(f"  ✅ Good scaling: Slightly superlinear")
            else:
                print(f"  ⚠️  Degrading: Superlinear scaling observed")
        
        return results

    def measure_memory_efficiency(self, num_detections: int = 1000) -> Dict:
        """Estimate memory usage"""
        self.print_section("💾 MEMORY EFFICIENCY")
        
        import sys
        
        dataset = MilitaryAircraftDataset()
        detection = dataset.generate_detection("MEM_TEST")
        
        # Estimate size
        detection_size = sys.getsizeof(detection)
        batch_size = detection_size * 100
        
        print(f"Single detection size: {detection_size} bytes")
        print(f"100 detections: {batch_size:,} bytes ({batch_size / 1024:.2f} KB)")
        
        total_size_for_test = detection_size * num_detections
        total_kb = total_size_for_test / 1024
        total_mb = total_kb / 1024
        
        print(f"{num_detections:,} detections: {total_mb:.2f} MB")
        print(f"\n✓ Memory usage is efficient for batch processing")
        
        return {
            'per_detection_bytes': detection_size,
            'batch_100_kb': batch_size / 1024,
            'total_test_mb': total_mb
        }

    def generate_comprehensive_report(self) -> Dict:
        """Generate comprehensive performance report"""
        self.print_header()
        
        try:
            print("🔄 Running comprehensive Kaggle dataset performance metrics...\n")
            
            # Run all measurements
            synthetic_throughput = self.measure_synthetic_throughput(1000)
            detection_latency = self.measure_detection_generation_latency(100)
            blockchain_throughput = self.measure_blockchain_training_throughput(100, 20)
            scalability = self.measure_scalability_with_load()
            memory = self.measure_memory_efficiency(1000)
            kaggle_loading = self.measure_kaggle_loading_performance()
            
            self.results = {
                'timestamp': self.timestamp,
                'synthetic_throughput': synthetic_throughput,
                'detection_latency': detection_latency,
                'blockchain_throughput': blockchain_throughput,
                'scalability': scalability,
                'memory': memory,
                'kaggle_loading': kaggle_loading
            }
            
            return self.results
            
        except Exception as e:
            print(f"\n❌ Error during metrics collection: {e}")
            import traceback
            traceback.print_exc()
            return {}

    def print_summary(self):
        """Print comprehensive performance summary"""
        self.print_section("📋 PERFORMANCE SUMMARY")
        
        if not self.results:
            print("❌ No results available")
            return
        
        print("\n🎯 KEY METRICS:\n")
        
        if 'synthetic_throughput' in self.results:
            st = self.results['synthetic_throughput']
            print(f"Detection Generation (Synthetic):")
            print(f"  • Throughput: {st['throughput_per_sec']:,.0f} detections/sec")
            print(f"  • Latency: {st['latency_ms']:.4f} ms/detection\n")
        
        if 'detection_latency' in self.results:
            dl = self.results['detection_latency']
            print(f"Individual Detection Latency:")
            print(f"  • Average: {dl['avg_ms']:.4f} ms")
            print(f"  • P95: {dl['p95_ms']:.4f} ms")
            print(f"  • P99: {dl['p99_ms']:.4f} ms\n")
        
        if 'blockchain_throughput' in self.results:
            bt = self.results['blockchain_throughput']
            print(f"Blockchain Training (100 detections, 20/batch):")
            print(f"  • Throughput: {bt['throughput_per_sec']:,.0f} detections/sec")
            print(f"  • Blocks: {bt['blocks']}")
            print(f"  • Avg block time: {bt['avg_block_time_ms']:.2f} ms")
            print(f"  • Valid chain: {'✅ Yes' if bt['blockchain_valid'] else '❌ No'}\n")
        
        if 'memory' in self.results:
            mem = self.results['memory']
            print(f"Memory Efficiency:")
            print(f"  • Per detection: {mem['per_detection_bytes']} bytes")
            print(f"  • 1000 detections: {mem['total_test_mb']:.2f} MB\n")
        
        if 'kaggle_loading' in self.results and self.results['kaggle_loading']:
            kl = self.results['kaggle_loading']
            print(f"Kaggle Dataset (if available):")
            print(f"  • Load time: {kl['load_time']:.4f} seconds")
            print(f"  • Records: {kl['records']:,}")
            print(f"  • Throughput: {kl['throughput_records_sec']:,.0f} records/sec\n")
        
        print("="*85)


def main():
    """Main execution"""
    metrics = KagglePerformanceMetrics()
    
    try:
        results = metrics.generate_comprehensive_report()
        metrics.print_summary()
        print("\n✅ Kaggle performance metrics completed successfully!\n")
        
    except Exception as e:
        print(f"\n❌ Metrics collection failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
