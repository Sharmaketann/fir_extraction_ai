# API Usage Guide

## Starting the Server

```bash
python main.py
```

Server will start at: `http://localhost:8000`

## API Endpoints

### 1. Extract Single FIR Document

**Endpoint:** `POST /extract`

**cURL Example:**

```bash
curl -X POST "http://localhost:8000/extract" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_fir_document.pdf"
```

**Python Example:**

```python
import requests

url = "http://localhost:8000/extract"
files = {"file": open("your_fir_document.pdf", "rb")}
response = requests.post(url, files=files)
result = response.json()
print(result)
```

### 2. Extract Multiple FIR Documents (Batch)

**Endpoint:** `POST /extract/batch`

**cURL Example:**

```bash
curl -X POST "http://localhost:8000/extract/batch" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "files=@fir1.pdf" \
     -F "files=@fir2.pdf" \
     -F "files=@fir3.jpg"
```

**Python Example:**

```python
import requests

url = "http://localhost:8000/extract/batch"
files = [
    ("files", open("fir1.pdf", "rb")),
    ("files", open("fir2.pdf", "rb")),
    ("files", open("fir3.jpg", "rb"))
]
response = requests.post(url, files=files)
result = response.json()
print(result)
```

### 3. Health Check

**Endpoint:** `GET /health`

**cURL Example:**

```bash
curl -X GET "http://localhost:8000/health"
```

### 4. Supported Formats

**Endpoint:** `GET /supported-formats`

**cURL Example:**

```bash
curl -X GET "http://localhost:8000/supported-formats"
```

## Response Format

### Successful Extraction Response

```json
{
  "success": true,
  "confidence_score": 0.85,
  "extraction_method": "rule_based_high_confidence",
  "fir_data": {
    "basic_information": {
      "fir_no": "0440",
      "fir_date": "31/12/2021",
      "fir_time": "14:11",
      "police_station": "कासारवडवली",
      "district": "ठाणे शहर",
      "year": "2021"
    },
    "complainant_details": {
      "name": "अनििाश रमेश वाकऴे",
      "father_husband_name": null,
      "date_of_birth": "1994",
      "nationality": "भारत",
      "occupation": null,
      "phone": "7039699798",
      "address": "ता01, जी बी रोड ठाणे , समता िगर ातलीाडा..."
    },
    "incident_details": {
      "occurrence_date": "30/12/2021",
      "occurrence_time": "13:00",
      "place_of_occurrence": "ठाणे शहर",
      "information_type": "लेखी",
      "description": "मी क. अविाश रमेश वाके वय 27 वशȶ..."
    },
    "legal_sections": {
      "acts_and_sections": [
        {
          "serial_no": "1",
          "act": "भारतीय दंड संहहता १८६०",
          "section": "३४"
        },
        {
          "serial_no": "2",
          "act": "भारतीय दंड संहहता १८६०",
          "section": "४०६"
        }
      ]
    },
    "accused_information": {
      "accused_details": [
        {
          "name": "ͩकरण अमत बिसोडे",
          "address": "मलंगगडरो कãयाण, गणेश चौक, कासारवडवली, ठाणे शहर, महाराçĚ"
        }
      ]
    },
    "property_details": {
      "total_value": null
    },
    "officer_details": {
      "investigating_officer": "RAJESH KALYANAPPA BABSHETTY",
      "rank": "I (Inspector)",
      "number": "PBMH54368"
    }
  },
  "analysis": {
    "incident_summary": "FIR No: 0440 | Date: 31/12/2021 | Police Station: कासारवडवली | Complainant: अनििाश रमेश वाकऴे | Sections: ३४, ४०६, ४२० | Accused: ͩकरण अमत बिसोडे, अतल कमार वमा[, मिजीत ससंग | Incident: मी क. अविाश रमेश वाके वय 27 वशȶ, åयवसाय-ͫडलेवरी बय, राह. Ǿम िं. 01, èवताȬचे घर, हटfमसी षौचालयाÍया बाजला,समतािगर ातलीाडा, घोडबंदर रोड, ठाणे. ǔçचम. मोि. 7039699798 सम¢ ोलीस ठाÖयात हजर राहि ͩया[द सलहि देतो कȧ, मी िमद ×यावर मागील 08 वशा[ासि मी माझे कट...",
    "key_entities": {
      "PERSON": ["अनििाश रमेश वाकऴे", "ͩकरण अमत बिसोडे"],
      "GPE": ["ठाणे", "कासारवडवली"],
      "DATE": ["31/12/2021", "30/12/2021"]
    },
    "key_phrases": ["delivery", "fraud", "cheating", "mobile", "police"],
    "sentiment": "negative"
  },
  "metadata": {
    "original_filename": "0440 Publish FIR.pdf",
    "file_size": 245760,
    "text_length": 15420,
    "fields_extracted": 18,
    "processing_notes": []
  }
}
```

### Error Response

```json
{
  "success": false,
  "error": "Extraction failed: Could not extract sufficient text from document",
  "filename": "corrupted_file.pdf"
}
```

## Supported File Formats

- **PDF**: `.pdf`
- **Images**: `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`
- **Max file size**: 10MB per file
- **Batch limit**: 10 files per request

## Testing with Different Files

### 1. Test with Image Files

```bash
# JPG image
curl -X POST "http://localhost:8000/extract" \
     -F "file=@fir_scan.jpg"

# PNG image
curl -X POST "http://localhost:8000/extract" \
     -F "file=@fir_document.png"
```

### 2. Test with Multiple Formats

```bash
# Mixed format batch
curl -X POST "http://localhost:8000/extract/batch" \
     -F "files=@fir1.pdf" \
     -F "files=@fir2.jpg" \
     -F "files=@fir3.png"
```

### 3. Test Error Handling

```bash
# Unsupported format (should return error)
curl -X POST "http://localhost:8000/extract" \
     -F "file=@document.docx"

# Large file (should return error if >10MB)
curl -X POST "http://localhost:8000/extract" \
     -F "file=@large_file.pdf"
```

## Integration Examples

### JavaScript/Node.js

```javascript
const FormData = require("form-data")
const fs = require("fs")
const axios = require("axios")

const form = new FormData()
form.append("file", fs.createReadStream("fir_document.pdf"))

axios
  .post("http://localhost:8000/extract", form, {
    headers: form.getHeaders(),
  })
  .then((response) => {
    console.log(response.data)
  })
  .catch((error) => {
    console.error(error)
  })
```

### PHP

```php
<?php
$curl = curl_init();

curl_setopt_array($curl, array(
  CURLOPT_URL => 'http://localhost:8000/extract',
  CURLOPT_RETURNTRANSFER => true,
  CURLOPT_POST => true,
  CURLOPT_POSTFIELDS => array(
    'file' => new CURLFile('fir_document.pdf')
  ),
));

$response = curl_exec($curl);
curl_close($curl);

$result = json_decode($response, true);
print_r($result);
?>
```

## Performance Tips

1. **Image Quality**: Higher resolution images (300+ DPI) give better OCR results
2. **File Format**: PDF files with embedded text are processed faster than scanned images
3. **Batch Processing**: Use batch endpoint for multiple files to reduce overhead
4. **File Size**: Compress large images before upload for faster processing

## Error Codes

- **400**: Bad request (invalid file format, file too large)
- **422**: Validation error (missing file)
- **500**: Internal server error (processing failed)

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation with Swagger UI.
