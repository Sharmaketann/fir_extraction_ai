#!/usr/bin/env python3
"""
Test script for FIR extraction system
Tests the complete pipeline with the reference FIR document
"""

import os
import json
import logging
from hybrid_engine import process_document

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_fir_extraction():
    """Test FIR extraction with the reference document"""
    
    # Reference FIR document
    test_file = "0440 Publish FIR.pdf"
    
    if not os.path.exists(test_file):
        logger.error(f"Test file not found: {test_file}")
        return False
    
    try:
        logger.info(f"Testing FIR extraction with: {test_file}")
        
        # Process the document
        result = process_document(test_file)
        
        # Print results
        print("\n" + "="*80)
        print("FIR EXTRACTION TEST RESULTS")
        print("="*80)
        
        if result.get("success"):
            print(f"✅ Extraction Status: SUCCESS")
            print(f"📊 Confidence Score: {result.get('confidence_score', 0):.2f}")
            print(f"🔧 Primary Method: {result.get('extraction_method', 'unknown')}")
            
            # Basic Information
            basic_info = result.get("fir_data", {}).get("basic_information", {})
            print(f"\n📋 BASIC INFORMATION:")
            print(f"   FIR No: {basic_info.get('fir_no', 'Not found')}")
            print(f"   Date: {basic_info.get('fir_date', 'Not found')}")
            print(f"   Time: {basic_info.get('fir_time', 'Not found')}")
            print(f"   Police Station: {basic_info.get('police_station', 'Not found')}")
            print(f"   District: {basic_info.get('district', 'Not found')}")
            
            # Complainant Details
            complainant = result.get("fir_data", {}).get("complainant_details", {})
            print(f"\n👤 COMPLAINANT DETAILS:")
            print(f"   Name: {complainant.get('name', 'Not found')}")
            print(f"   DOB: {complainant.get('date_of_birth', 'Not found')}")
            print(f"   Phone: {complainant.get('phone', 'Not found')}")
            print(f"   Address: {complainant.get('address', 'Not found')[:100]}..." if complainant.get('address') else "   Address: Not found")
            
            # Legal Sections
            legal_sections = result.get("fir_data", {}).get("legal_sections", {}).get("acts_and_sections", [])
            print(f"\n⚖️  LEGAL SECTIONS:")
            if legal_sections:
                for section in legal_sections:
                    print(f"   Section {section.get('section', 'N/A')}: {section.get('act', 'N/A')}")
            else:
                print("   No legal sections found")
            
            # Accused Information
            accused_list = result.get("fir_data", {}).get("accused_information", {}).get("accused_details", [])
            print(f"\n🎯 ACCUSED DETAILS:")
            if accused_list:
                for i, accused in enumerate(accused_list, 1):
                    print(f"   {i}. Name: {accused.get('name', 'Not found')}")
                    print(f"      Address: {accused.get('address', 'Not found')}")
            else:
                print("   No accused details found")
            
            # Incident Summary
            analysis = result.get("analysis", {})
            summary = analysis.get("incident_summary", "No summary available")
            print(f"\n📝 INCIDENT SUMMARY:")
            print(f"   {summary}")
            
            # Key Entities
            entities = analysis.get("key_entities", {})
            print(f"\n🏷️  KEY ENTITIES:")
            for entity_type, entity_list in entities.items():
                if entity_list:
                    print(f"   {entity_type}: {', '.join(entity_list[:3])}{'...' if len(entity_list) > 3 else ''}")
            
            # Processing Metadata
            metadata = result.get("metadata", {})
            print(f"\n📊 PROCESSING METADATA:")
            print(f"   Text Length: {metadata.get('text_length', 0)} characters")
            print(f"   Fields Extracted: {metadata.get('fields_extracted', 0)}")
            
            processing_notes = metadata.get('processing_notes', [])
            if processing_notes:
                print(f"   Processing Notes:")
                for note in processing_notes:
                    print(f"     - {note}")
            
            print("\n" + "="*80)
            
            # Save detailed results to file
            with open("test_results.json", "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            logger.info("Test results saved to test_results.json")
            
            return True
            
        else:
            print(f"❌ Extraction Status: FAILED")
            print(f"Error: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        logger.error(f"Test failed with exception: {e}")
        print(f"❌ Test failed: {e}")
        return False

def validate_extraction_quality(result):
    """Validate the quality of extraction results"""
    if not result.get("success"):
        return False, "Extraction failed"
    
    fir_data = result.get("fir_data", {})
    basic_info = fir_data.get("basic_information", {})
    
    # Check critical fields
    critical_fields = {
        "fir_no": basic_info.get("fir_no"),
        "police_station": basic_info.get("police_station"),
        "complainant_name": fir_data.get("complainant_details", {}).get("name")
    }
    
    missing_critical = [field for field, value in critical_fields.items() if not value]
    
    if missing_critical:
        return False, f"Missing critical fields: {', '.join(missing_critical)}"
    
    confidence = result.get("confidence_score", 0)
    if confidence < 0.5:
        return False, f"Low confidence score: {confidence:.2f}"
    
    return True, "Extraction quality acceptable"

if __name__ == "__main__":
    print("🚀 Starting FIR Extraction System Test")
    print("="*50)
    
    success = test_fir_extraction()
    
    if success:
        print("\n✅ Test completed successfully!")
        print("📁 Check test_results.json for detailed output")
    else:
        print("\n❌ Test failed!")
        print("📋 Check logs for error details")
    
    print("\n" + "="*50)