# Linux - Normal Use Notes

## When to Use ACA Mode

Use ACA mode when you need:
- Local bounded numerical compute (vector similarity, matrix multiplication)
- Standalone operation without CNX platform
- Testing or utilization of ACA capabilities
- CPU-based compute operations

**Do NOT use ACA mode when:**
- You need full CNX platform features
- You need GPU acceleration (CuPy not installed, GTX 960m limited)
- You need integrated platform services

## How to Start ACA Mode

### Quick Start
```bash
cd ~/cnx-aca-deploy-linux
./start_aca_mode_linux.sh
```

This will:
- Activate the ACA virtual environment
- Display mode information
- Open an interactive shell with ACA ready

### Manual Start
```bash
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
python -c "from aca_standalone.aca_standalone_entry import ACAStandalone; aca = ACAStandalone()"
```

## How to Validate ACA Mode

### Quick Validation
```bash
cd ~/cnx-aca-deploy-linux
./validate_aca_mode_linux.sh
```

This will:
- Run smoke tests
- Run pytest validation
- Report pass/fail status

### Expected Result
- All smoke tests pass (4/4)
- All validation tests pass (8/8)
- No errors reported

## How to Stop ACA Mode

### Quick Stop
```bash
deactivate
```

Or use the helper:
```bash
./stop_aca_mode_linux.sh
```

This will:
- Deactivate the ACA virtual environment
- Return you to normal system operation
- No cleanup required

## How to Return to Existing System Mode

Simply close the terminal or type `deactivate` to exit ACA mode. The existing CNX system is completely unaffected and can be used normally.

## Where Logs Are Found

**Operations log:** `~/cnx-aca-deploy-linux/extensions/aca/logs/aca_operations.jsonl`

Logs contain:
- Operation timestamps
- Mode used (CPU/GPU)
- Latency measurements
- Success/failure status

## Known Limitations

### GPU Tier
- **Status:** Not available
- **Reason:** CuPy not installed
- **Hardware limitation:** GTX 960m has limited VRAM (2GB) and older architecture
- **Impact:** CPU-only operation
- **Workaround:** CuPy installation may not work well on GTX 960m due to age and VRAM limits
  ```bash
  source .venv/bin/activate
  pip install cupy-cuda11x  # Try CUDA 11x for older GPUs
  ```

### Hardware
- **Available:** GTX 960m (2GB VRAM, Maxwell architecture, 2015)
- **Utilized:** CPU only (GPU not used without CuPy)
- **GPU compatibility:** GTX 960m supports CUDA 7.5+, may have limited CuPy support

### Performance
- **Vector similarity:** ~0.26-0.35ms (100x128 vectors)
- **Matrix multiplication:** ~0.09-0.13ms (64x64 matrices)
- **Mode:** CPU

## What Is Integrated with Existing System

### Integrated
- **None** - ACA operates as a standalone capability

### Not Integrated
- **CNX platform services** - ACA does not use CNX platform
- **Existing configs** - ACA uses defaults, doesn't touch CNX configs
- **Existing venv** - ACA uses dedicated venv
- **Network ports** - ACA doesn't use network ports

## Daily Use Workflow

### Typical Session
```bash
# 1. Start ACA mode
cd ~/cnx-aca-deploy-linux
./start_aca_mode_linux.sh

# 2. Use ACA
from aca_standalone.aca_standalone_entry import ACAStandalone
import numpy as np

aca = ACAStandalone()
query = np.random.randn(128)
corpus = np.random.randn(1000, 128)
result = aca.vector_similarity_batch(query, corpus, top_k=10)

# 3. Stop ACA mode
deactivate
```

### Validation Before Use
```bash
# Validate before important work
./validate_aca_mode_linux.sh
```

## Remote Access

To use ACA mode remotely:
```bash
ssh linuxbox
cd ~/cnx-aca-deploy-linux
./start_aca_mode_linux.sh
```

## Troubleshooting

### Import Error
```bash
# Make sure you're in the right directory and venv is active
cd ~/cnx-aca-deploy-linux
source .venv/bin/activate
```

### Tests Failing
```bash
# Run validation for detailed output
./validate_aca_mode_linux.sh
```

### Permission Denied
```bash
# Make scripts executable
chmod +x ~/cnx-aca-deploy-linux/*.sh
```

### Performance Issues
- Check if GPU acceleration is needed
- GTX 960m may not provide significant GPU acceleration due to age and VRAM limits
- CPU mode may be more stable for this hardware
- Verify workload size is appropriate

### GPU Installation Issues
If CuPy fails to install or run on GTX 960m:
- This is expected due to GPU age and limited VRAM
- Stick with CPU mode for stability
- GTX 960m is not recommended for GPU compute workloads

## Safety Notes

- **No silent changes:** ACA mode requires explicit launch
- **Complete isolation:** ACA uses separate venv and deployment workspace
- **Reversible:** Can be stopped anytime without affecting existing system
- **No conflicts:** No path, port, dependency, or config conflicts with existing system

## Hardware-Specific Notes

### GTX 960m Limitations
- **VRAM:** 2GB (limited for large workloads)
- **CUDA Compute Capability:** 5.0 (Maxwell architecture)
- **Age:** Older GPU (2015)
- **Recommendation:** CPU mode is more stable and practical for this hardware

### Ollama Port
- **Port 11434:** In use by Ollama on this system
- **ACA Impact:** None (ACA doesn't use network ports)
- **Coexistence:** Clean (no conflicts)