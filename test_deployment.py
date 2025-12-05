#!/usr/bin/env python3
"""
Test script for FIR Document Extraction System deployment
Run this before deploying to ensure everything works correctly.
"""

import os
import sys
import time
import requests
import subprocess
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")

    try:
        import fastapi
        import uvicorn
        import paddleocr
        import transformers
        import spacy
        import cv2
        import fitz
        import nltk

        print("✅ All core imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_ocr_initialization():
    """Test OCR engine initialization (lazy loading)"""
    print("🔍 Testing OCR engine initialization...")

    try:
        from ocr_engine import get_ocr_engine
        # This should not fail during import
        print("✅ OCR engine import successful")

        # Test lazy initialization
        engine = get_ocr_engine()
        print("✅ OCR engine lazy initialization successful")
        return True
    except Exception as e:
        print(f"❌ OCR engine failed: {e}")
        return False

def test_nlp_initialization():
    """Test NLP engine initialization (lazy loading)"""
    print("🔍 Testing NLP engine initialization...")

    try:
        from nlp_engine import get_nlp_engine
        # This should not fail during import
        print("✅ NLP engine import successful")

        # Test lazy initialization
        engine = get_nlp_engine()
        print("✅ NLP engine lazy initialization successful")
        return True
    except Exception as e:
        print(f"❌ NLP engine failed: {e}")
        return False

def test_fir_extraction():
    """Test FIR extraction pipeline"""
    print("🔍 Testing FIR extraction pipeline...")

    try:
        from extractor_rules import extract_known_fields
        from hybrid_engine import process_document

        # Test with sample text
        sample_text = """
        FIR No. 0440
        Police Station: कासारवडवली
        Complainant: अनििाश रमेश वाकऴे
        """

        result = extract_known_fields(sample_text)
        print(f"✅ Rule-based extraction successful: {len(result)} fields extracted")

        # Test hybrid engine (this will test OCR and NLP lazy loading)
        pdf_path = "0440 Publish FIR.pdf"
        if os.path.exists(pdf_path):
            result = process_document(pdf_path)
            print("✅ Hybrid engine processing successful"            return True
        else:
            print("⚠️  Sample PDF not found, skipping full pipeline test")
            return True

    except Exception as e:
        print(f"❌ FIR extraction failed: {e}")
        return False

def test_fastapi_app():
    """Test FastAPI app creation"""
    print("🔍 Testing FastAPI app...")

    try:
        from main import app
        print("✅ FastAPI app created successfully")
        return True
    except Exception as e:
        print(f"❌ FastAPI app failed: {e}")
        return False

def run_all_tests():
    """Run all deployment tests"""
    print("🚀 FIR Document Extraction System - Deployment Test Suite")
    print("=" * 60)

    tests = [
        ("Import Test", test_imports),
        ("OCR Engine Test", test_ocr_initialization),
        ("NLP Engine Test", test_nlp_initialization),
        ("FIR Extraction Test", test_fir_extraction),
        ("FastAPI App Test", test_fastapi_app),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1

    print(f"\n🎯 Overall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Ready for deployment.")
        return True
    else:
        print("⚠️  Some tests failed. Please fix issues before deploying.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)