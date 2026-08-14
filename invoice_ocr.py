import os
import re
import csv
import json
import cv2
import numpy as np
import pytesseract
from PIL import Image
from pdf2image import convert_from_path

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.EXE"
POPPLER_PATH = r"C:\Users\HP\Downloads\Release-26.02.0-0\poppler-26.02.0\Library\bin"

FIELD_PATTERNS = {
    "invoice_number": r"(?:invoice\s*(?:number|no|#)|inv\s*(?:no|#)?)\s*[:\-]?\s*([A-Za-z0-9\-\/]+)",
    "date": r"(?:invoice\s*)?date\s*[:\-]?\s*(\d{1,2}[-/]\w{3,9}[-/]\d{2,4}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
    "customer": r"(?:customer|customer\s*name|bill\s*to|name)\s*[:\-]?\s*([^\n]+)",
    "amount": r"(?:grand\s*total|total\s*amount|total|amount\s*due|amount)\s*[:\-]?\s*(?:Rs\.?|INR|₹|\$)?\s*([\d,]+(?:\.\d{1,2})?)",
    "status": r"(?:status|payment\s*status)\s*[:\-]?\s*(paid|unpaid|pending|completed|cancelled)"
}

PSM_MODES_TO_TRY = [3, 6, 11]


def preprocess_image(pil_image):
    gray = np.array(pil_image.convert("L"))
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    denoised = cv2.medianBlur(thresh, 3)
    return denoised


def get_best_psm_result(processed_img, psm_list=PSM_MODES_TO_TRY):
    best_result = {"psm": None, "confidence": -1, "text": ""}

    for psm in psm_list:
        config = f"--psm {psm}"

        data = pytesseract.image_to_data(
            processed_img,
            config=config,
            output_type=pytesseract.Output.DICT
        )

        confidences = []

        for c in data["conf"]:
            try:
                value = float(c)
                if value >= 0:
                    confidences.append(value)
            except:
                pass

        avg_conf = sum(confidences) / len(confidences) if confidences else 0

        text = pytesseract.image_to_string(
            processed_img,
            config=config
        )

        if avg_conf > best_result["confidence"]:
            best_result = {
                "psm": psm,
                "confidence": round(avg_conf, 2),
                "text": text.strip()
            }

    return best_result


def extract_from_image(filepath):
    image = Image.open(filepath)
    processed = preprocess_image(image)
    return get_best_psm_result(processed)


def extract_from_pdf(filepath):
    pages = convert_from_path(
        filepath,
        dpi=300,
        poppler_path=POPPLER_PATH
    )

    combined_text = ""
    confidences = []
    psm_used = []

    for page in pages:
        processed = preprocess_image(page)
        best = get_best_psm_result(processed)

        combined_text += best["text"] + "\n"
        confidences.append(best["confidence"])
        psm_used.append(best["psm"])

    return {
        "psm": psm_used,
        "confidence": round(
            sum(confidences) / len(confidences), 2
        ) if confidences else 0,
        "text": combined_text.strip()
    }


def extract_fields(text):
    extracted = {}

    for field, pattern in FIELD_PATTERNS.items():
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        extracted[field] = (
            match.group(1).strip()
            if match
            else None
        )

    return extracted


def display_result(result):
    fields = extract_fields(result["text"])

    print("========== EXTRACTED DETAILS ==========\n")

    for field, value in fields.items():
        print(
            f"{field.replace('_', ' ').title():<20}: {value}"
        )

    print("\n========================================")
    print("OCR Confidence       :", result["confidence"])
    print("Best PSM             :", result["psm"])

    return fields


def save_json(result, fields, output_path="../output.json"):
    data = {
        "confidence": result["confidence"],
        "psm": result["psm"],
        "extracted_fields": fields,
        "raw_text": result["text"]
    }

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("JSON saved:", os.path.abspath(output_path))


def save_csv(fields, result, output_path="../output.csv"):
    data = {
        **fields,
        "confidence": result["confidence"],
        "psm": result["psm"]
    }

    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=data.keys()
        )

        writer.writeheader()
        writer.writerow(data)

    print("CSV saved:", os.path.abspath(output_path))

#for testing
image_path = r"C:\Users\HP\Downloads\receipt-ocr-original.jpg"

result = extract_from_image(image_path)

fields = display_result(result)

save_json(result, fields)
save_csv(fields, result)

#or
pdf_path = r"C:\Users\HP\Downloads\zoho-invoice-simple-template.pdf"

result = extract_from_pdf(pdf_path)

fields = display_result(result)

save_json(result, fields)
save_csv(fields, result)
