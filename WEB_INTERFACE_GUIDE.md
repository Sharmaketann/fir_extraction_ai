# Web Interface Guide

## Overview

The FIR Document Extraction System now includes a complete web interface that provides an intuitive way to upload documents, view extraction results, and interact with the AI system through a chat interface.

## Features

### 🌐 **Web Interface**

- **Modern UI**: Clean, responsive design using TailwindCSS
- **Drag & Drop**: Easy file upload with drag-and-drop support
- **Real-time Processing**: Live updates during document processing
- **Mobile Friendly**: Responsive design works on all devices

### 📄 **Document Processing**

- **PDF Support**: Upload PDF files up to 10MB
- **Visual Feedback**: Progress indicators and status updates
- **Detailed Results**: Comprehensive extraction results display
- **Confidence Scoring**: Visual confidence indicators

### 💬 **Chat Interface**

- **Q&A System**: Ask questions about uploaded documents
- **Natural Language**: Conversational interface similar to ChatGPT
- **Context Aware**: Answers based on extracted document data
- **Real-time Responses**: Instant answers with typing indicators

### 🎓 **Training Mode**

- **Model Training**: Upload documents to improve system accuracy
- **Training Feedback**: Visual confirmation of training data addition
- **Progress Tracking**: Monitor training dataset growth

## Getting Started

### 1. Start the Web Server

```bash
python main.py
```

The web interface will be available at: `http://localhost:8000`

### 2. Upload a Document

1. **Click the upload area** or **drag and drop** a PDF file
2. **File validation** ensures only PDF files under 10MB are accepted
3. **File preview** shows the selected document name

### 3. Extract Data

1. **Click "Extract Data"** to process the document
2. **Loading indicator** shows processing progress
3. **Results panel** displays extracted information with confidence scores

### 4. Ask Questions

1. **Chat interface** becomes active after document extraction
2. **Type questions** about the FIR document
3. **Get instant answers** based on extracted data

### 5. Train the Model

1. **Click "Train Model"** to add document to training dataset
2. **Training confirmation** shows successful addition
3. **Dataset statistics** track training progress

## Interface Components

### Header Section

- **System Title**: FIR Document Extraction System
- **Description**: AI-powered extraction information
- **Status Indicator**: Shows system is running

### Upload Panel

- **File Drop Zone**: Drag and drop or click to upload
- **File Information**: Shows selected file details
- **Action Buttons**: Extract Data and Train Model options
- **Progress Indicator**: Shows processing status

### Chat Interface

- **Message History**: Scrollable conversation view
- **Question Input**: Text field for asking questions
- **Send Button**: Submit questions for processing
- **Typing Indicator**: Shows when AI is responding

### Results Panel

- **Confidence Score**: Visual progress bar showing extraction confidence
- **Basic Information**: FIR number, date, police station, district
- **Complainant Details**: Name, contact information, address
- **Legal Sections**: Acts and sections applied
- **Accused Information**: Details of accused persons
- **Incident Summary**: AI-generated summary of the incident
- **Processing Metadata**: Technical details about extraction

### Footer Information

- **System Information**: OCR engine, NLP framework details
- **How It Works**: Step-by-step process explanation
- **Technologies Used**: Key technologies and frameworks
- **Credits**: Open source acknowledgments

## Sample Questions

### Basic Information

- "What is the FIR number?"
- "When was this FIR filed?"
- "Which police station handled this case?"
- "What district is this from?"

### Complainant Details

- "Who is the complainant?"
- "What is the complainant's phone number?"
- "Where does the complainant live?"

### Legal Information

- "What sections are applied in this case?"
- "Which acts are mentioned?"
- "What are the legal charges?"

### Case Details

- "Who are the accused?"
- "What happened in this case?"
- "Can you summarize the incident?"

### General Queries

- "Tell me about this FIR"
- "What are the main details?"
- "Who was involved in this case?"

## Response Examples

### Question: "What is the FIR number?"

**Answer**: "The FIR number is 0440."

### Question: "When was this FIR filed?"

**Answer**: "The FIR was filed on 31/12/2021 at 14:11."

### Question: "Who is the complainant?"

**Answer**: "The complainant is अनििाश रमेश वाकऴे."

### Question: "What happened in this case?"

**Answer**: "Here's a summary of the incident: FIR No: 0440 | Date: 31/12/2021 | Police Station: कासारवडवली | Complainant: अनििाश रमेश वाकऴे | This case involves delivery fraud where the complainant was cheated during a delivery transaction..."

## Technical Details

### Frontend Technologies

- **HTML5**: Modern semantic markup
- **TailwindCSS**: Utility-first CSS framework
- **JavaScript**: Vanilla JS for interactivity
- **Font Awesome**: Icon library
- **Responsive Design**: Mobile-first approach

### Backend Integration

- **FastAPI**: Python web framework
- **Static Files**: Served via FastAPI StaticFiles
- **JSON API**: RESTful endpoints for data exchange
- **File Upload**: Multipart form data handling

### API Endpoints Used

- `GET /` - Serve web interface
- `POST /extract` - Extract document data
- `POST /train` - Add to training dataset
- `POST /ask` - Answer questions about document
- `GET /health` - System health check

### Security Features

- **File Validation**: Type and size checking
- **Error Handling**: Graceful error management
- **Input Sanitization**: Safe handling of user input
- **CORS Support**: Cross-origin request handling

## Customization

### Styling

- **Colors**: Modify TailwindCSS classes in HTML
- **Layout**: Adjust grid and flexbox layouts
- **Typography**: Change font sizes and weights
- **Icons**: Replace Font Awesome icons

### Functionality

- **File Types**: Extend support beyond PDF
- **Question Types**: Add more Q&A patterns
- **UI Components**: Add new interface elements
- **Animations**: Enhance visual feedback

### Branding

- **Logo**: Add company/organization logo
- **Colors**: Apply brand color scheme
- **Footer**: Customize footer information
- **Title**: Change system name and description

## Troubleshooting

### Common Issues

1. **"Frontend not found" error**

   - Ensure `static/index.html` exists
   - Check file permissions

2. **File upload fails**

   - Verify file is PDF format
   - Check file size is under 10MB
   - Ensure server has write permissions

3. **Chat not working**

   - Extract document first before asking questions
   - Check browser console for JavaScript errors

4. **Styling issues**

   - Verify TailwindCSS CDN is loading
   - Check browser compatibility

5. **Slow processing**
   - Large files take more time
   - Check server resources
   - Monitor network connection

### Browser Compatibility

- **Chrome**: Fully supported
- **Firefox**: Fully supported
- **Safari**: Fully supported
- **Edge**: Fully supported
- **Mobile Browsers**: Responsive design supported

## Future Enhancements

### Planned Features

- **Multi-file Upload**: Process multiple documents simultaneously
- **Export Options**: Download results as JSON, CSV, or PDF
- **User Accounts**: Save processing history
- **Advanced Search**: Search through processed documents
- **Batch Training**: Upload multiple training documents
- **Real-time Collaboration**: Share documents with team members

### Performance Improvements

- **Caching**: Cache processed results
- **Compression**: Compress large files
- **CDN**: Use content delivery network for static assets
- **Database**: Store results in database for faster retrieval

This web interface provides a complete, user-friendly solution for FIR document processing with modern web technologies and intuitive design.
