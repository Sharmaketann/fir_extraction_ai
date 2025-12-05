import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import os
from paddleocr import PaddleOCR
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCREngine:
    def __init__(self):
        """Initialize OCR engine with PaddleOCR for Hindi/English text recognition"""
        try:
            # Initialize PaddleOCR with minimal configuration first
            # Defer heavy model loading until first use
            try:
                # Start with basic configuration - models will load on first use
                self.ocr_model = None  # Lazy load
                self._initialized = False
                logger.info("OCR engine configured for lazy initialization")

            except Exception as e:
                logger.error(f"Failed to configure OCR engine: {e}")
                self.ocr_model = None
                self._initialized = False
            logger.info("OCR engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize OCR engine: {e}")
            raise

    def preprocess_image(self, image_path):
        """Preprocess image for better OCR accuracy"""
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Morphological operations to clean up
            kernel = np.ones((1, 1), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Save preprocessed image
            preprocessed_path = f"temp_preprocessed_{os.path.basename(image_path)}"
            cv2.imwrite(preprocessed_path, cleaned)
            
            return preprocessed_path
            
        except Exception as e:
            logger.error(f"Image preprocessing failed: {e}")
            return image_path  # Return original if preprocessing fails

    def _ensure_initialized(self):
        """Ensure OCR model is initialized before use"""
        if not self._initialized or self.ocr_model is None:
            try:
                logger.info("Initializing PaddleOCR model...")
                # Initialize with Hindi support for Devanagari
                self.ocr_model = PaddleOCR(
                    use_angle_cls=True,
                    lang='hi',
                    use_gpu=False,
                    show_log=False
                )
                self._initialized = True
                logger.info("PaddleOCR model initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize PaddleOCR: {e}")
                # Fallback to basic model
                try:
                    self.ocr_model = PaddleOCR(use_angle_cls=True, show_log=False)
                    self._initialized = True
                    logger.info("PaddleOCR fallback model initialized")
                except Exception as e2:
                    logger.error(f"Failed to initialize fallback OCR: {e2}")
                    raise RuntimeError("OCR engine initialization failed")

    def extract_text_from_image(self, image_path):
        """Extract text from image using PaddleOCR"""
        try:
            # Ensure model is initialized
            self._ensure_initialized()

            # Preprocess image for better OCR
            processed_path = self.preprocess_image(image_path)

            # Perform OCR
            result = self.ocr_model.ocr(processed_path, cls=True)

            # Clean up preprocessed image
            if processed_path != image_path and os.path.exists(processed_path):
                os.remove(processed_path)

            # Extract text from results
            extracted_text = ""
            if result and result[0]:
                for line in result[0]:
                    if len(line) >= 2 and line[1]:
                        text = line[1][0] if isinstance(line[1], tuple) else line[1]
                        confidence = line[1][1] if isinstance(line[1], tuple) and len(line[1]) > 1 else 1.0

                        # Only include text with reasonable confidence
                        if confidence > 0.5:
                            extracted_text += text + "\n"

            return extracted_text.strip()

        except Exception as e:
            logger.error(f"OCR extraction failed for {image_path}: {e}")
            return ""

    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF using both digital text and OCR"""
        try:
            pdf_document = fitz.open(pdf_path)
            full_text = ""
            
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                
                # First try to extract digital text
                digital_text = page.get_text()
                
                if digital_text.strip():
                    # If digital text exists and is substantial, use it
                    full_text += digital_text + "\n"
                    logger.info(f"Extracted digital text from page {page_num + 1}")
                else:
                    # If no digital text, use OCR on the page image
                    logger.info(f"No digital text found on page {page_num + 1}, using OCR")
                    
                    # Convert page to image
                    mat = fitz.Matrix(2.0, 2.0)  # Higher resolution for better OCR
                    pix = page.get_pixmap(matrix=mat)
                    img_path = f"temp_page_{page_num}.png"
                    pix.save(img_path)
                    
                    # Extract text using OCR
                    ocr_text = self.extract_text_from_image(img_path)
                    full_text += ocr_text + "\n"
                    
                    # Clean up temporary image
                    if os.path.exists(img_path):
                        os.remove(img_path)
            
            pdf_document.close()
            return full_text.strip()
            
        except Exception as e:
            logger.error(f"PDF text extraction failed for {pdf_path}: {e}")
            return ""

    def extract_text(self, file_path):
        """Main method to extract text from any supported file format"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.pdf':
                return self.extract_text_from_pdf(file_path)
            elif file_extension in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
                return self.extract_text_from_image(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return ""

# Global OCR engine instance - lazy initialization
_ocr_engine = None

def get_ocr_engine():
    """Get OCR engine instance with lazy initialization"""
    global _ocr_engine
    if _ocr_engine is None:
        try:
            _ocr_engine = OCREngine()
        except Exception as e:
            logger.error(f"Failed to initialize OCR engine: {e}")
            # Return a fallback that raises an error when used
            class FallbackOCREngine:
                def extract_text(self, file_path):
                    raise RuntimeError(f"OCR engine not available: {e}")
            _ocr_engine = FallbackOCREngine()
    return _ocr_engine

def extract_text(file_path):
    """Convenience function for text extraction"""
    return get_ocr_engine().extract_text(file_path)
