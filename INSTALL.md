# Installation Guide

## Quick Setup

### Option 1: Automated Setup (Recommended)

```bash
# 1. Download/clone the project
# 2. Run the automated setup
python setup.py
```

### Option 2: Manual Installation

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Download spaCy model
python -m spacy download en_core_web_sm

# 4. Test installation
python test_fir_extraction.py
```

## Troubleshooting

### Version Conflicts

If you encounter the PaddlePaddle version error:

```bash
# Install latest compatible versions
pip install paddlepaddle>=3.0.0
pip install paddleocr>=2.7.0
pip install opencv-python>=4.8.0
```

### System Dependencies

**Ubuntu/Debian:**

```bash
sudo apt-get update
sudo apt-get install -y libgl1-mesa-glx libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1
```

**macOS:**

```bash
brew install opencv
```

**Windows:**
Most dependencies install via pip. If you encounter issues:

```bash
pip install --upgrade setuptools wheel
```

### PyTorch Installation

For CPU-only (smaller download):

```bash
pip install torch>=2.1.0 --index-url https://download.pytorch.org/whl/cpu
```

For GPU support (if CUDA available):

```bash
pip install torch>=2.1.0 --index-url https://download.pytorch.org/whl/cu118
```

### spaCy Model Issues

```bash
python -m spacy download en_core_web_sm --upgrade
```

## Verification

After installation, verify everything works:

```bash
# Test the system
python test_fir_extraction.py

# Start the API server
python main.py

# Check API documentation
# Visit: http://localhost:8000/docs
```

## Common Issues

1. **"No module named 'paddleocr'"**

   - Solution: `pip install paddleocr>=2.7.0`

2. **"Can't find model 'en_core_web_sm'"**

   - Solution: `python -m spacy download en_core_web_sm`

3. **OpenCV import errors**

   - Solution: `pip install opencv-python>=4.8.0`

4. **Memory issues during processing**

   - Reduce image resolution in OCR settings
   - Process smaller batches

5. **Permission errors on Linux/macOS**
   - Use `sudo` for system package installation
   - Ensure proper file permissions

## Hardware Requirements

- **Minimum**: 4GB RAM, 2GB free disk space
- **Recommended**: 8GB RAM, 5GB free disk space
- **GPU**: Optional, but improves processing speed
- **Python**: 3.8 or higher required

## Next Steps

Once installed successfully:

1. **Test with sample document**: `python test_fir_extraction.py`
2. **Start API server**: `python main.py`
3. **Read the main README.md** for usage instructions
4. **Check API docs** at `http://localhost:8000/docs`
