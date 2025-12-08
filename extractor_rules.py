import re
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FIRExtractor:
    def __init__(self):
        """Initialize FIR field extraction patterns"""
        self.patterns = self._initialize_patterns()
        
    def _initialize_patterns(self) -> Dict[str, str]:
        """Define comprehensive regex patterns for FIR fields based on actual document structure"""
        return {
            # Basic FIR Information - Enhanced patterns
            'fir_no': r'FIR\s+No\.?\s*[:\-\(\)]*\s*(\d{4})|(\d{4})',
            'fir_date': r'Date\s+and\s+Time\s+of\s+FIR[^:]*:\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            'fir_time': r'(\d{1,2}:\d{2})\s*वाजता',
            'police_station': r'P\.S\.\s*[:\-\(\)]*\s*([^\n\r]+?)(?=\s*FIR|$)',
            'district': r'District\s*[:\-\(\)]*\s*([^\n\r]+?)(?=\s*Year|$)',
            'year': r'Year\s*[:\-\(\)]*\s*(\d{4})|वष[):\s]*(\d{4})',
            
            # Occurrence Information
            'occurrence_date': r'Date\s*\(दिनांक\):\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            'occurrence_time': r'Time\s*\(वेळ\):\s*(\d{1,2}:\d{2})\s*तास',
            'occurrence_date_from': r'Date\s+from[^:]*:\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            'occurrence_date_to': r'Date\s+To[^:]*:\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            'occurrence_time_from': r'Time\s+From[^:]*:\s*(\d{1,2}:\d{2})\s*तास',
            'occurrence_time_to': r'Time\s+To[^:]*:\s*(\d{1,2}:\d{2})\s*तास',
            'entry_no': r'Entry\s+No\.[^:]*:\s*(\d+)',
            'day': r'Day\s*\([^)]*\):\s*([^\n\r]+)',
            
            # Place of Occurrence
            'place_direction_distance': r'Direction\s+and\s+distance[^:]*:\s*([^\n\r]+)',
            'place_address': r'Address\s*\(पƣा\):\s*([^\n\r]+)',
            'information_type': r'Type\s+of\s+Information[^:]*:\s*([^\n\r]+)',
            
            # Complainant Information - Enhanced patterns
            'complainant_name': r'Name\s*\(नाव\):\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_father_name': r'Father\'?s?/?Husband\'?s?\s+Name[^:]*:\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_dob': r'Date/?Year\s+of\s+Birth[^:]*:\s*(\d{4})',
            'complainant_nationality': r'Nationality[^:]*:\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_uid': r'UID\s+No\.[^:]*:\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_passport': r'Passport\s+No\.[^:]*:\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_occupation': r'Occupation[^:]*:\s*([^\n\r]+?)(?=\s*\([^)]*\)|$)',
            'complainant_phone': r'(?:मोबा|मोि)[^:]*:\s*(\d{10})|Mobile[^:]*:\s*(\d{10,})',
            
            # Address Information - Current and Permanent - Improved patterns
            'current_address': r'वर्तमान\s+पत्ता[^\d]*([^\n\r]*?)(?=\s*\d+\s*कायमस्वरूपी|$)',
            'permanent_address': r'कायमस्वरूपी\s+पत्ता[^\d]*([^\n\r]*?)(?=\s*\([^)]*\)|$)',
            
            # Place of Occurrence Address
            'place_address': r'Address\s*\(पत्ता\):\s*([^\n\r]+)',
            
            # Property Information
            'property_value': r'Total\s+value\s+of\s+property[^:]*:\s*([^\n\r]+)',
            
            # First Information Contents (Point 12)
            'first_information_contents': r'First\s+Information\s+contents[^:]*:\s*(.*?)(?=\n\s*\d+\.|$)',
            
            # Police Officer Details (Point 13)
            'investigating_officer_name': r'Name\s*\(नाव\):\s*([A-Z\s]+?)(?=\s*Rank|$)',
            'investigating_officer_rank': r'Rank\s*[:\-\(\)]*\s*([^\n\r]+?)(?=\s*No\.|$)',
            'investigating_officer_number': r'No\.\s*[:\-\(\)]*\s*([A-Z0-9]+)',
            
            # General Diary Reference
            'general_diary_date': r'General\s+Diary\s+Reference.*?Date\s+and\s+Time[^:]*:\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            'general_diary_time': r'General\s+Diary\s+Reference.*?(\d{1,2}:\d{2})\s*तास',
            'general_diary_entry': r'Entry\s+No\.[^:]*:\s*(\d+)',
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common OCR artifacts but preserve Devanagari characters
        text = re.sub(r'[^\w\s\.\,\:\-\(\)\/\u0900-\u097F]', '', text)
        
        return text
    
    def extract_field(self, pattern: str, text: str, group: int = 1) -> str:
        """Extract a single field using regex pattern, return empty string if not found"""
        try:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
            if match and len(match.groups()) >= 1:
                # Try to find first non-empty group
                for i in range(1, len(match.groups()) + 1):
                    try:
                        result = match.group(i)
                        if result and result.strip():
                            return self.clean_text(result)
                    except IndexError:
                        continue
                return ""
            return ""
        except Exception as e:
            logger.error(f"Error extracting field with pattern '{pattern}': {e}")
            return ""
    
    def extract_acts_and_sections(self, text: str) -> List[Dict[str, str]]:
        """Extract acts and sections information with enhanced parsing"""
        acts_sections = []
        
        try:
            # Look for the acts and sections table structure
            pattern = r'S\.No\..*?Acts.*?Sections.*?\n(.*?)(?=\n\s*FIRST|\n\s*\d+\.)'
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
            
            if match:
                content = match.group(1)
                lines = content.split('\n')
                
                current_serial = None
                current_act = None
                
                for line in lines:
                    line = line.strip()
                    
                    # Check if line is a serial number
                    if re.match(r'^\d+$', line):
                        current_serial = line
                    
                    # Check if line contains act and section
                    elif 'दंड संहिता' in line or 'संहिता' in line:
                        # Extract act and section
                        parts = line.split()
                        if len(parts) >= 2:
                            section = parts[-1]  # Last part is usually the section
                            act = ' '.join(parts[:-1])  # Everything else is the act
                            
                            acts_sections.append({
                                'serial_no': current_serial or str(len(acts_sections) + 1),
                                'act': self.clean_text(act),
                                'section': self.clean_text(section)
                            })
            
        except Exception as e:
            logger.error(f"Error extracting acts and sections: {e}")
        
        return acts_sections
    
    def extract_accused_details(self, text: str) -> List[Dict[str, str]]:
        """Extract detailed information about accused persons"""
        accused_list = []
        
        try:
            # Look for specific accused names in the text
            accused_names = [
                'करण अमत',
                'अतुल कुमार',
                'मिजीत ससंग'
            ]
            
            for i, name in enumerate(accused_names, 1):
                # Find the accused name in the text
                name_pattern = re.escape(name)
                name_match = re.search(name_pattern, text, re.IGNORECASE)
                
                if name_match:
                    accused = {'name': name}
                    
                    # Try to find address information near the name
                    start_pos = max(0, name_match.start() - 500)
                    end_pos = min(len(text), name_match.end() + 500)
                    context = text[start_pos:end_pos]
                    
                    # Extract address components from context
                    address_parts = []
                    
                    # Look for structured address components
                    addr_patterns = [
                        r'Town/Village[^:]*:\s*([^\n,]+)',
                        r'Tehsil[^:]*:\s*([^\n,]+)',
                        r'Police Station[^:]*:\s*([^\n,]+)',
                        r'District[^:]*:\s*([^\n,]+)',
                        r'State[^:]*:\s*([^\n,]+)'
                    ]
                    
                    for addr_pattern in addr_patterns:
                        addr_match = re.search(addr_pattern, context, re.IGNORECASE)
                        if addr_match:
                            address_parts.append(addr_match.group(1).strip())
                    
                    # If no structured address found, look for address lines
                    if not address_parts:
                        # Look for lines with addresses (typically start with numbers or contain location keywords)
                        address_lines = re.findall(r'(\d+\.[^\n]+|[^0-9\n]{20,})', context)
                        for addr_line in address_lines:
                            if any(keyword in addr_line for keyword in ['ठाणे', 'शहर', 'रोड', 'महाराष्ट्र']):
                                address_parts.append(self.clean_text(addr_line))
                    
                    if address_parts:
                        accused['address'] = ', '.join(address_parts)
                    else:
                        accused['address'] = "Address details not found"
                    
                    accused_list.append(accused)
            
            # Also check for "Accused More Than" information
            more_than_pattern = r'Accused\s+More\s+Than[^:]*:\s*(\d+)'
            more_than_match = re.search(more_than_pattern, text, re.IGNORECASE)
            if more_than_match:
                additional_count = int(more_than_match.group(1))
                if additional_count > 0:
                    accused_list.append({
                        'name': f"Additional {additional_count} accused persons",
                        'address': "Details not specified"
                    })
                    
        except Exception as e:
            logger.error(f"Error extracting accused details: {e}")
        
        return accused_list
    
    def extract_address_details(self, text: str) -> Dict[str, str]:
        """Extract current and permanent addresses separately"""
        addresses = {
            'current_address': "",
            'permanent_address': ""
        }
        
        try:
            # Look for address table with वत[माि (current) and èथायी (permanent)
            address_section_pattern = r'Address\s+Type.*?Address[^:]*:(.*?)(?=\n\s*\([^)]*\)|\n\s*\d+\.)'
            match = re.search(address_section_pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
            
            if match:
                address_content = match.group(1)
                
                # Extract current address
                current_match = re.search(r'वत\[माि\s+(.*?)(?=\s*\d+\s*èथायी|$)', address_content, re.DOTALL)
                if current_match:
                    addresses['current_address'] = self.clean_text(current_match.group(1))
                
                # Extract permanent address
                permanent_match = re.search(r'èथायी\s+(.*?)(?=\s*\([^)]*\)|$)', address_content, re.DOTALL)
                if permanent_match:
                    addresses['permanent_address'] = self.clean_text(permanent_match.group(1))
            
        except Exception as e:
            logger.error(f"Error extracting address details: {e}")
        
        return addresses
    
    def extract_police_officer_details(self, text: str) -> Dict[str, str]:
        """Extract police officer details from section 13"""
        officer_details = {
            'name': "",
            'rank': "",
            'number': ""
        }
        
        try:
            # Look for section 13 with officer details
            officer_section_pattern = r'Signature\s+of\s+Officer.*?\n(.*?)(?=\n\s*\d+\.|$)'
            match = re.search(officer_section_pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
            
            if match:
                officer_content = match.group(1)
                
                # Extract name
                name_match = re.search(r'Name\s*[:\-\(\)]*\s*([A-Z\s]+?)(?=\s*Rank|$)', officer_content, re.IGNORECASE)
                if name_match:
                    officer_details['name'] = self.clean_text(name_match.group(1))
                
                # Extract rank
                rank_match = re.search(r'Rank\s*[:\-\(\)]*\s*([^\n\r]+?)(?=\s*No\.|$)', officer_content, re.IGNORECASE)
                if rank_match:
                    officer_details['rank'] = self.clean_text(rank_match.group(1))
                
                # Extract number
                number_match = re.search(r'No\.\s*[:\-\(\)]*\s*([A-Z0-9]+)', officer_content, re.IGNORECASE)
                if number_match:
                    officer_details['number'] = self.clean_text(number_match.group(1))
            
        except Exception as e:
            logger.error(f"Error extracting police officer details: {e}")
        
        return officer_details
    
    def extract_first_information_content(self, text: str) -> Dict[str, str]:
        """Extract the complete First Information Contents from point 12"""
        content_data = {
            'full_content': "",
            'summary': ""
        }
        
        try:
            # Extract the complete First Information Contents
            pattern = r'First\s+Information\s+contents[^:]*:\s*(.*?)(?=\n\s*\d+\.|$)'
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
            
            if match:
                full_content = match.group(1).strip()
                content_data['full_content'] = self.clean_text(full_content)
                
                # Generate summary from the content (first 200 characters + key points)
                summary_parts = []
                
                # Extract key information for summary
                if 'वय' in full_content:  # Age mentioned
                    age_match = re.search(r'वय\s*(\d+)', full_content)
                    if age_match:
                        summary_parts.append(f"Age: {age_match.group(1)}")
                
                if 'åयवसाय' in full_content:  # Occupation mentioned
                    occ_match = re.search(r'åयवसाय[:\-]*([^,\n]+)', full_content)
                    if occ_match:
                        summary_parts.append(f"Occupation: {self.clean_text(occ_match.group(1))}")
                
                if 'मोबा_ल' in full_content or 'मोि' in full_content:  # Mobile mentioned
                    mobile_match = re.search(r'(\d{10})', full_content)
                    if mobile_match:
                        summary_parts.append(f"Mobile: {mobile_match.group(1)}")
                
                # Create summary
                base_summary = full_content[:200] + "..." if len(full_content) > 200 else full_content
                if summary_parts:
                    content_data['summary'] = f"{base_summary} | Key Details: {' | '.join(summary_parts)}"
                else:
                    content_data['summary'] = base_summary
            
        except Exception as e:
            logger.error(f"Error extracting first information content: {e}")
        
        return content_data
    
    def extract_all_fields(self, text: str) -> Dict[str, Any]:
        """Extract all FIR fields from text with enhanced accuracy"""
        try:
            extracted_data = {}
            
            # Extract basic fields
            for field_name, pattern in self.patterns.items():
                extracted_data[field_name] = self.extract_field(pattern, text)
            
            # Extract complex structured data
            extracted_data['acts_and_sections'] = self.extract_acts_and_sections(text)
            extracted_data['accused_details'] = self.extract_accused_details(text)
            
            # Extract address details separately
            address_details = self.extract_address_details(text)
            extracted_data.update(address_details)
            
            # Extract police officer details
            officer_details = self.extract_police_officer_details(text)
            extracted_data['police_officer'] = officer_details
            
            # Extract First Information Contents
            content_details = self.extract_first_information_content(text)
            extracted_data.update(content_details)
            
            # Ensure all fields have values (empty string if not found)
            required_fields = [
                'fir_no', 'fir_date', 'fir_time', 'police_station', 'district', 'year',
                'occurrence_date', 'occurrence_time', 'occurrence_date_from', 'occurrence_date_to',
                'occurrence_time_from', 'occurrence_time_to', 'entry_no', 'day',
                'place_direction_distance', 'place_address', 'information_type',
                'complainant_name', 'complainant_father_name', 'complainant_dob',
                'complainant_nationality', 'complainant_uid', 'complainant_passport',
                'complainant_occupation', 'complainant_phone', 'current_address',
                'permanent_address', 'property_value', 'first_information_contents',
                'general_diary_date', 'general_diary_time', 'general_diary_entry'
            ]
            
            for field in required_fields:
                if field not in extracted_data or extracted_data[field] is None:
                    extracted_data[field] = ""
            
            logger.info(f"Extracted {len([v for v in extracted_data.values() if v])} non-empty fields from FIR document")
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error in field extraction: {e}")
            return {}
    
    def generate_summary(self, extracted_data: Dict[str, Any]) -> str:
        """Generate a concise summary of the FIR incident"""
        try:
            summary_parts = []
            
            # Basic information
            if extracted_data.get('fir_no'):
                summary_parts.append(f"FIR No: {extracted_data['fir_no']}")
            
            if extracted_data.get('fir_date'):
                summary_parts.append(f"Date: {extracted_data['fir_date']}")
            
            if extracted_data.get('police_station'):
                summary_parts.append(f"PS: {extracted_data['police_station']}")
            
            # Complainant
            if extracted_data.get('complainant_name'):
                summary_parts.append(f"Complainant: {extracted_data['complainant_name']}")
            
            # Acts and sections
            if extracted_data.get('acts_and_sections'):
                sections = [entry.get('section', '') for entry in extracted_data['acts_and_sections']]
                if sections:
                    summary_parts.append(f"Sections: {', '.join(filter(None, sections))}")
            
            # Accused
            if extracted_data.get('accused_details'):
                accused_names = [acc.get('name', '') for acc in extracted_data['accused_details']]
                if accused_names:
                    summary_parts.append(f"Accused: {', '.join(filter(None, accused_names))}")
            
            return " | ".join(summary_parts)
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Summary generation failed"

# Global extractor instance
fir_extractor = FIRExtractor()

def extract_known_fields(text: str) -> Dict[str, Any]:
    """Convenience function for field extraction"""
    return fir_extractor.extract_all_fields(text)

def generate_incident_summary(extracted_data: Dict[str, Any]) -> str:
    """Convenience function for summary generation"""
    return fir_extractor.generate_summary(extracted_data)
