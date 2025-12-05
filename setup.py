#!/usr/bin/env python3
"""
Setup script for FIR Document Extraction System
Handles installation of dependencies and system setup
"""

import subprocess
import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_command(command, description):
    """Run a system command with error handling"""
    try:
        logger.info(f"Running: {description}")
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        logger.info(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {description} failed: {e}")
        logger.error(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("❌ Python 3.8 or higher is required")
        return False
    logger.info(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_requirements():
    """Install Python requirements"""
    logger.info("Installing Python dependencies...")
    
    # First, upgrade pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing requirements"):
        return False
    
    return True

def install_spacy_model():
    """Install spaCy English model"""
    logger.info("Installing spaCy English model...")
    return run_command(f"{sys.executable} -m spacy download en_core_web_sm", "Installing spaCy model")

def install_system_dependencies():
    """Install system dependencies based on OS"""
    import platform
    
    system = platform.system().lower()
    logger.info(f"Detected system: {system}")
    
    if system == "linux":
        # Ubuntu/Debian dependencies
        commands = [
            "sudo apt-get update",
            "sudo apt-get install -y libgl1-mesa-glx libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1"
        ]
        for cmd in commands:
            if not run_command(cmd, f"Installing Linux dependencies: {cmd}"):
                logger.warning("⚠️  Some system dependencies may not have installed correctly")
                break
    
    elif system == "darwin":  # macOS
        if not run_command("brew --version", "Checking Homebrew"):
            logger.warning("⚠️  Homebrew not found. Please install Homebrew first: https://brew.sh/")
        else:
            run_command("brew install opencv", "Installing OpenCV via Homebrew")
    
    elif system == "windows":
        logger.info("Windows detected. Most dependencies should install via pip.")
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = ["logs", "temp", "results"]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            logger.info(f"✅ Created directory: {directory}")
        except Exception as e:
            logger.error(f"❌ Failed to create directory {directory}: {e}")
            return False
    
    return True

def test_installation():
    """Test if installation was successful"""
    logger.info("Testing installation...")
    
    try:
        # Test imports
        import fastapi
        import uvicorn
        import paddleocr
        import cv2
        import fitz
        import spacy
        import transformers
        import torch
        
        logger.info("✅ All core modules imported successfully")
        
        # Test spaCy model
        try:
            nlp = spacy.load("en_core_web_sm")
            logger.info("✅ spaCy English model loaded successfully")
        except OSError:
            logger.warning("⚠️  spaCy English model not found. Run: python -m spacy download en_core_web_sm")
        
        # Test PaddleOCR initialization
        try:
            # Try Hindi first for Devanagari script support
            ocr = paddleocr.PaddleOCR(use_angle_cls=True, lang='hi')
            logger.info("✅ PaddleOCR initialized successfully with Hindi support")
        except Exception as e:
            try:
                # Fallback to English
                ocr = paddleocr.PaddleOCR(use_angle_cls=True, lang='en')
                logger.info("✅ PaddleOCR initialized with English support")
            except Exception as e2:
                logger.warning(f"⚠️  PaddleOCR initialization warning: {e2}")
        
        return True
        
    except ImportError as e:
        logger.error(f"❌ Import test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 FIR Document Extraction System Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        logger.error("❌ Failed to create necessary directories")
        sys.exit(1)
    
    # Install system dependencies
    install_system_dependencies()
    
    # Install Python requirements
    if not install_requirements():
        logger.error("❌ Failed to install Python requirements")
        sys.exit(1)
    
    # Install spaCy model
    if not install_spacy_model():
        logger.warning("⚠️  spaCy model installation failed. You can install it manually later.")
    
    # Test installation
    if test_installation():
        print("\n" + "=" * 50)
        print("✅ Setup completed successfully!")
        print("\n🎯 Next steps:")
        print("1. Test the system: python test_fir_extraction.py")
        print("2. Start the API server: python main.py")
        print("3. Visit http://localhost:8000/docs for API documentation")
        print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("⚠️  Setup completed with warnings.")
        print("Some components may not work correctly.")
        print("Check the logs above for details.")
        print("=" * 50)

if __name__ == "__main__":
    main()