# Linux First-Use Operator Notes

## Quick Start

### Where to Run From
Open terminal and navigate to:
```
~/cnx-aca-deploy-linux
```

### How to Activate Environment
```bash
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
```

Or use the convenience wrapper:
```bash
./run_local_linux.sh
```

### How to Start
```bash
# Method 1: Using wrapper
./run_local_linux.sh

# Method 2: Manual activation
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
python -c "from aca_standalone.aca_standalone_entry import ACAStandalone; aca = ACAStandalone()"
```

### How to Validate
```bash
# Method 1: Using wrapper
./validate_local_linux.sh

# Method 2: Manual
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
pytest tests/aca/test_aca_standalone.py -v
```

### How to Stop
```bash
# Deactivate the virtual environment
deactivate

# Or simply exit the terminal
```

### Where Logs Appear
Operations log: `~/cnx-aca-deploy-linux/extensions/aca/logs/aca_operations.jsonl`

### Known Limitations
- **GPU tier not available**: CuPy is not installed. To enable GPU support, install CuPy:
  ```bash
  source .venv/bin/activate
  pip install cupy-cuda11x  # or cupy-cuda12x depending on CUDA version
  ```
- **Hardware**: GTX 960m available (older GPU, limited VRAM)
- **Memory**: System memory available (check with `free -h`)

## Example Usage

```python
from aca_standalone.aca_standalone_entry import ACAStandalone
import numpy as np

# Initialize
aca = ACAStandalone()

# Run preflight (optional - auto-runs on first compute)
result = aca.preflight()
print(f"Preflight passed: {result['passed']}")

# Vector similarity
query = np.random.randn(128)
corpus = np.random.randn(1000, 128)
result = aca.vector_similarity_batch(query, corpus, top_k=10)
print(f"Status: {result['status']}")
print(f"Mode: {result['mode']}")
print(f"Latency: {result['latency_ms']:.2f}ms")

# Matrix multiplication
a = np.random.randn(256, 256)
b = np.random.randn(256, 256)
result = aca.dense_matrix_multiply(a, b)
print(f"Status: {result['status']}")
print(f"Mode: {result['mode']}")
print(f"Latency: {result['latency_ms']:.2f}ms")
```

## Troubleshooting

### Import Error
If you get import errors, make sure you're in the correct directory and the venv is activated:
```bash
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
```

### NumPy Not Found
If NumPy is not found, reinstall dependencies:
```bash
source .venv/bin/activate
pip install numpy pytest
```

### Tests Failing
If tests fail, run the validation wrapper for detailed output:
```bash
./validate_local_linux.sh
```

### Permission Denied
If you get permission denied on wrapper scripts, make them executable:
```bash
chmod +x ~/cnx-aca-deploy-linux/*.sh
```

## Performance Notes

- **CPU mode**: Currently running in CPU mode (no GPU)
- **Vector similarity**: ~0.35ms for 100x128 vectors
- **Matrix multiplication**: ~0.13ms for 64x64 matrices
- **GPU potential**: GTX 960m available but limited (older GPU, 2GB VRAM)
- **GPU compatibility**: GTX 960m supports CUDA 7.5+, may work with CuPy but limited by VRAM

## Hardware-Specific Notes

### GTX 960m Limitations
- **VRAM**: 2GB (limited for large workloads)
- **CUDA Compute Capability**: 5.0 (Maxwell architecture)
- **Age**: Older GPU (2015), may have compatibility issues with newer CuPy versions
- **Recommendation**: CPU mode may be more stable for this hardware

### GPU Installation (Optional)
If you want to try GPU mode on GTX 960m:
```bash
source .venv/bin/activate
pip install cupy-cuda11x  # Try CUDA 11x first for older GPUs
```

If CuPy fails to install or run, stick with CPU mode.

## Next Steps

1. Run validation: `./validate_local_linux.sh`
2. Try example usage above
3. (Optional) Try installing CuPy for GPU support (may not work well on GTX 960m)
4. Review documentation in `docs/` directory

## Remote Access

This deployment is on the Linux machine at 192.168.15.118. To access remotely:
```bash
ssh linuxbox
cd ~/cnx-aca-deploy-linux
./run_local_linux.sh
```