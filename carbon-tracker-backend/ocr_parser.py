import cv2
import pytesseract
import re
import os

def extract_units(image_path: str) -> float:
    """
    Extract electricity units (kWh) from uploaded bill image using OCR.
    Handles basic processing and regex search to extract numbers near 'kWh' or 'units'.
    """
    # Ensure image exists
    if not os.path.exists(image_path):
        print(f"File not found: {image_path}")
        return 0.0

    try:
        # Read image
        image = cv2.imread(image_path)
        
        # Convert to grayscale for better OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        
        # Extract text
        text = pytesseract.image_to_string(thresh)
        
        # Regex to find standard kWh representations (e.g., 250 kWh, 250.5 units)
        pattern = r'(\\d+(\\.\\d+)?)?\\s*(?i)(kwh|units)'
        matches = re.finditer(pattern, text)
        
        for match in matches:
            val = match.group(1)
            if val is not None:
                return float(val)
                
        # Fallback: Just look for a numeric string near keywords in text lines
        lines = text.split('\\n')
        for line in lines:
            line_lower = line.lower()
            if 'kwh' in line_lower or 'unit' in line_lower:
                numbers = re.findall(r'\\d+\\.\\d+|\\d+', line)
                if numbers:
                    return float(numbers[-1])  # Usually the last number on the line is the total
                    
        return 0.0 # Could not extract

    except Exception as e:
        print(f"OCR Error: {e}")
        return 0.0
