# Smart Invoice OCR

OCR-based invoice and receipt text extraction using Python.

## Features

- Image OCR
- PDF OCR
- Image preprocessing
- Multiple Tesseract PSM modes
- OCR confidence score
- Invoice field extraction
- JSON export
- CSV export

## Tech Stack

- Python
- OpenCV
- Tesseract OCR
- Pillow
- PDF2Image
- NumPy
- Pandas

## Workflow

Image / PDF  
↓  
Image Preprocessing  
↓  
Tesseract OCR  
↓  
PSM Selection  
↓  
Confidence Score  
↓  
Field Extraction  
↓  
JSON / CSV

## Output Fields

- Invoice Number
- Date
- Customer
- Amount
- Payment Status

## Note

Tesseract OCR and Poppler must be installed locally for PDF and OCR processing.
