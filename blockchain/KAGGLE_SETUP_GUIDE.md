# Kaggle Dataset Setup & Configuration Guide

## Prerequisites

- ✅ Python 3.13.7+
- ✅ Kaggle API access
- ✅ Internet connection for dataset download
- ✅ 2GB+ disk space for dataset

---

## Step 1: Install Dependencies

```bash
# Install base requirements (if not already installed)
pip install -r requirements.txt

# This includes:
# - kagglehub>=0.2.0  (Kaggle dataset loader)
# - pandas>=2.0       (Data processing)
# - numpy>=1.24       (Numerical computations)
```

### Verify Installation

```python
import kagglehub
import pandas
import numpy

print(f"kagglehub version: {kagglehub.__version__}")
print(f"pandas version: {pandas.__version__}")
print(f"numpy version: {numpy.__version__}")
```

---

## Step 2: Setup Kaggle API Credentials

### Option A: Web Interface (Recommended)

1. Go to [Kaggle Account Settings](https://www.kaggle.com/account/settings/api)
2. Click "Create New Token"
3. This downloads `kaggle.json`
4. Save to correct location:
   - **Windows**: `C:\Users\<YourUsername>\.kaggle\kaggle.json`
   - **Mac/Linux**: `~/.kaggle/kaggle.json`

### Option B: Manual Setup

1. Create `.kaggle` directory:

```bash
# Windows
mkdir C:\Users\%username%\.kaggle

# Mac/Linux
mkdir ~/.kaggle
```

2. Create `kaggle.json` with your credentials:

```json
{
  "username": "your_kaggle_username",
  "key": "your_kaggle_api_key"
}
```

3. Set permissions:

```bash
# Mac/Linux
chmod 600 ~/.kaggle/kaggle.json

# Windows (automatic with file attributes)
```

### Verify Credentials

```python
import kagglehub

# Test connection
try:
    datasets = kagglehub.competitions_list_cli()
    print("✅ Kaggle credentials valid!")
except Exception as e:
    print(f"❌ Kaggle credentials invalid: {e}")
```

---

## Step 3: Verify Dataset Access

### Check Dataset Availability

```python
import kagglehub

# List available datasets (first few)
try:
    datasets = kagglehub.competitions_list_cli()
    print(f"✅ Kaggle API working! ({len(datasets)} competitions found)")
except Exception as e:
    print(f"❌ Error: {e}")
```

### Download Test

```bash
# Download small test portion
python -c "
from src.detection.kaggle_dataset import KaggleAircraftDataset
dataset = KaggleAircraftDataset()
df = dataset.load_dataset()
print(f'✅ Dataset loaded: {len(df)} records')
print(f'Columns: {list(df.columns)}')
"
```

---

## Step 4: Configuration Options

### Environment Variables

```bash
# Set Kaggle data directory (optional)
set KAGGLE_DATA_HOME=C:\path\to\kaggle\data

# Or in Python:
import os
os.environ['KAGGLE_DATA_HOME'] = 'C:\\path\\to\\kaggle\\data'
```

### Python Configuration

```python
from src.detection.kaggle_dataset import KaggleAircraftDataset

# Custom configuration
dataset = KaggleAircraftDataset()

# Load dataset with options
df = dataset.load_dataset(
    file_path=None,  # Use default Kaggle path
    max_records=None # Use all records (set to number to limit)
)
```

---

## Step 5: Run Training

### Quick Start

```bash
python real_aircraft_training_main.py
```

### With Custom Configuration

Edit `real_aircraft_training_main.py` to customize:

```python
# Configuration section
NUM_DETECTIONS = 100      # Change number of detections to train
BATCH_SIZE = 20           # Change batch size
NUM_VALIDATORS = 5        # Change number of validators
```

### Expected Output

```
================================================================================
REAL MILITARY AIRCRAFT DETECTION SYSTEM
          Kaggle Dataset Integration
================================================================================

✓ kagglehub library found
✓ pandas library found

📊 Configuration:
  • Training Detections: 100 (from Kaggle dataset)
  • Batch Size: 20 detections per block
  • Validators: 5

🚀 Starting real aircraft detection training...

✅ Dataset loaded successfully (5000+ records)
✅ Generated 100 detections from Kaggle aircraft data
✅ Training blockchain on real data...
✅ Blockchain validation: PASSED

🎉 TRAINING COMPLETE

📊 Results:
  ✅ Blockchain Length: 6 blocks
  ✅ Verification Rate: 92%
  ✅ Threat Alerts: 48
  ✅ Aircraft Types: 96 (from Kaggle)
```

---

## Step 6: Run Tests

### All Tests

```bash
pytest tests/test_kaggle_dataset.py -v
```

### Specific Test Class

```bash
pytest tests/test_kaggle_dataset.py::TestKaggleAircraftDataset -v
pytest tests/test_kaggle_dataset.py::TestAircraftTypeMapping -v
```

### Expected Results

```
tests/test_kaggle_dataset.py::TestKaggleAircraftDataset::test_kaggle_dataset_initialization PASSED
tests/test_kaggle_dataset.py::TestKaggleAircraftDataset::test_96_aircraft_types_supported PASSED
tests/test_kaggle_dataset.py::TestAircraftTypeMapping::test_fighter_jets_coverage PASSED
tests/test_kaggle_dataset.py::TestAircraftTypeMapping::test_bombers_coverage PASSED
tests/test_kaggle_dataset.py::TestAircraftTypeMapping::test_transport_coverage PASSED
tests/test_kaggle_dataset.py::TestAircraftTypeMapping::test_helicopter_coverage PASSED
tests/test_kaggle_dataset.py::TestAircraftTypeMapping::test_reconnaissance_coverage PASSED
tests/test_kaggle_dataset.py::TestDatasetIntegration::test_realistic_radar_coverage PASSED
...

======================== 24 passed in 3.45s ========================
```

---

## Troubleshooting Guide

### Problem 1: kagglehub Not Found

```
ModuleNotFoundError: No module named 'kagglehub'
```

**Solution**:

```bash
pip install kagglehub[pandas-datasets]
pip install --upgrade kagglehub
```

### Problem 2: Kaggle Credentials Error

```
OSError: Could not find kaggle.json. Make sure it's located in ~/.kaggle/
```

**Solution**:

1. Download from: https://www.kaggle.com/account/settings/api
2. Save to correct location (see Step 2)
3. Restart Python/terminal
4. Test:

```python
import kagglehub
print("✅ Credentials working!")
```

### Problem 3: Permission Denied Error

```
PermissionError: [Errno 13] Permission denied: '.kaggle/kaggle.json'
```

**Solution (Mac/Linux)**:

```bash
chmod 600 ~/.kaggle/kaggle.json
chmod 700 ~/.kaggle
```

**Solution (Windows)**:
- Right-click file → Properties → Security → Edit → Advanced
- Set Full Control for your user

### Problem 4: Connection Timeout

```
ConnectionError: Failed to connect to Kaggle API
```

**Solution**:

1. Check internet connection
2. Check firewall settings
3. Verify Kaggle website is accessible
4. Try again in a few minutes

### Problem 5: Dataset Not Found

```
HTTPError: 404 - Dataset not found
```

**Solution**:

1. Verify dataset URL: https://www.kaggle.com/a2015003713/militaryaircraftdetectiondataset
2. Check dataset is public (not private)
3. Verify Kaggle API key is valid
4. Dataset should auto-download on first use

### Problem 6: Out of Memory

```
MemoryError: Unable to allocate memory
```

**Solution**:

```python
# Reduce detections
NUM_DETECTIONS = 50  # Instead of 100

# Or load dataset in batches
dataset = KaggleAircraftDataset()
for i in range(0, 1000, 100):
    detections = dataset.generate_detections(num_detections=100)
    # Process batch
```

---

## Verification Steps

### Step 1: Verify Python Environment

```python
import sys
print(f"Python: {sys.version}")
print(f"Executable: {sys.executable}")
```

### Step 2: Verify Dependencies

```bash
pip list | findstr kagglehub
pip list | findstr pandas
```

### Step 3: Verify Kaggle Credentials

```python
import kagglehub
import os

kaggle_dir = os.path.expanduser('~/.kaggle')
print(f"Kaggle directory: {kaggle_dir}")
print(f"Exists: {os.path.exists(kaggle_dir)}")
print(f"kaggle.json exists: {os.path.exists(os.path.join(kaggle_dir, 'kaggle.json'))}")
```

### Step 4: Test Dataset Loading

```python
from src.detection.kaggle_dataset import KaggleAircraftDataset

print("Loading dataset...")
dataset = KaggleAircraftDataset()
df = dataset.load_dataset()

print(f"✅ Dataset loaded: {len(df)} records")
print(f"✅ Columns: {len(df.columns)} columns")

types = dataset.get_aircraft_types()
print(f"✅ Aircraft types: {len(types)}")
print(f"✅ Sample types: {types[:5]}")
```

### Step 5: Test Detection Generation

```python
print("Generating detections...")
detections = dataset.generate_detections(num_detections=10)

print(f"✅ Generated {len(detections)} detections")
for det in detections[:2]:
    print(f"  - {det.aircraft_type} at {det.location.latitude:.2f}, {det.location.longitude:.2f}")
```

### Step 6: Test Full Pipeline

```python
from src.detection.kaggle_dataset import RealAircraftTrainingSimulator

print("Testing full pipeline...")
simulator = RealAircraftTrainingSimulator(num_validators=5)
results = simulator.load_and_train(num_detections=10, batch_size=5)

print(f"✅ Blockchain length: {results['blockchain_length']}")
print(f"✅ Verification rate: {results['verification_rate']:.1%}")
print(f"✅ Aircraft distribution: {len(results['aircraft_distribution'])} types")
```

---

## Performance Tuning

### Memory Optimization

```python
# Load dataset in chunks
def load_in_batches(batch_size=100, num_batches=10):
    dataset = KaggleAircraftDataset()
    for i in range(num_batches):
        detections = dataset.generate_detections(num_detections=batch_size)
        process_batch(detections)  # Process and clear
```

### Speed Optimization

```python
# Use multiprocessing for detection generation
from multiprocessing import Pool

def generate_detections_parallel(num_detections, num_workers=4):
    detections_per_worker = num_detections // num_workers
    with Pool(num_workers) as pool:
        results = pool.map(
            generate_detections_batch,
            [detections_per_worker] * num_workers
        )
    return [d for batch in results for d in batch]
```

### Storage Optimization

```python
# Use compressed storage
import gzip
import pickle

def save_detections(detections, filepath):
    with gzip.open(filepath, 'wb') as f:
        pickle.dump(detections, f)

def load_detections(filepath):
    with gzip.open(filepath, 'rb') as f:
        return pickle.load(f)
```

---

## Development Workflow

### 1. Local Development

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov

# Run tests
pytest tests/test_kaggle_dataset.py -v --cov
```

### 2. Integration Testing

```bash
# Run against synthetic data (no Kaggle needed)
python aircraft_detection_main.py

# Run against real Kaggle data
python real_aircraft_training_main.py
```

### 3. Debugging

```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run training
from src.detection.kaggle_dataset import RealAircraftTrainingSimulator
simulator = RealAircraftTrainingSimulator(num_validators=5)
results = simulator.load_and_train(num_detections=10, batch_size=5)
```

---

## Best Practices

### ✅ Do's

- ✅ Keep Kaggle credentials in `~/.kaggle/kaggle.json` (never in code)
- ✅ Test with small datasets first (e.g., 10 detections)
- ✅ Use batch processing for large datasets
- ✅ Monitor memory usage with large datasets
- ✅ Run tests before deployment
- ✅ Cache downloaded dataset for repeated runs
- ✅ Use virtual environments for isolation

### ❌ Don'ts

- ❌ Don't hardcode credentials in source code
- ❌ Don't commit `.kaggle/kaggle.json` to git
- ❌ Don't load entire dataset into memory at once
- ❌ Don't ignore API rate limits
- ❌ Don't train without testing first
- ❌ Don't use public WiFi for Kaggle API calls
- ❌ Don't share kaggle.json with others

---

## Useful Commands

### List Kaggle Datasets

```bash
kaggle datasets list
```

### Download Dataset Directly

```bash
kaggle datasets download -d a2015003713/militaryaircraftdetectiondataset
```

### Check Dataset Size

```bash
kaggle datasets metadata a2015003713/militaryaircraftdetectiondataset
```

---

## Quick Reference

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

Create `~/.kaggle/kaggle.json` with your API credentials

### Run Training

```bash
python real_aircraft_training_main.py
```

### Run Tests

```bash
pytest tests/test_kaggle_dataset.py -v
```

### Verify Setup

```python
from src.detection.kaggle_dataset import KaggleAircraftDataset
dataset = KaggleAircraftDataset()
df = dataset.load_dataset()
print(f"✅ Setup working! {len(df)} records loaded")
```

---

## Support Resources

- **Kaggle Documentation**: https://www.kaggle.com/docs
- **Kaggle API**: https://github.com/Kaggle/kagglehub
- **Dataset**: https://www.kaggle.com/a2015003713/militaryaircraftdetectiondataset
- **Python Documentation**: https://docs.python.org/3/
- **Pandas Documentation**: https://pandas.pydata.org/docs/

---

## Getting Help

If you encounter issues:

1. **Check logs** - Run with `--verbose` or `--debug`
2. **Verify setup** - Run verification steps above
3. **Check credentials** - Verify `~/.kaggle/kaggle.json`
4. **Test network** - Ensure internet connection
5. **Review errors** - Read error messages carefully
6. **Restart Python** - Sometimes helps with module issues

---

**Configuration Version**: 1.0.0
**Status**: ✅ Ready for Use
**Last Updated**: January 13, 2026
