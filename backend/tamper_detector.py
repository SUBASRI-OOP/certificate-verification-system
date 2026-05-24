import hashlib
from PIL import Image, ImageChops, ImageEnhance, ExifTags
import cv2
import numpy as np
import io
import re
import fitz

class TamperDetector:
    def __init__(self, quality=90, threshold=10):
        self.quality = quality
        self.threshold = threshold
        # Known photo editing software signatures
        self.suspicious_software = [
            'photoshop', 'gimp', 'paint.net', 'corel', 'affinity', 'canva'
        ]
        self.suspicious_signatures = [
            b'photoshop', b'gimp', b'paint.net', b'canva',
            b'openai', b'chatgpt', b'dall-e', b'midjourney', b'stablediffusion',
            b'pdfannotator', b'ilovepdf', b'pdf24', b'nitro', b'photopea'
        ]

    def get_document_hash(self, file_bytes: bytes) -> str:
        """Returns the SHA-256 hash of the document bytes."""
        return hashlib.sha256(file_bytes).hexdigest()

    def check_binary_signatures(self, file_bytes: bytes) -> tuple[bool, str]:
        """Scans raw binary for advanced AI and editor signatures that bypass EXIF."""
        try:
            lower_bytes = file_bytes.lower()
            for susp in self.suspicious_signatures:
                if susp in lower_bytes:
                    return True, f"Deep scan flagged known AI/Editing signature: {susp.decode()}"
            return False, "No suspicious binary signatures found."
        except Exception:
            return False, "Binary scan skipped due to error."

    def check_metadata(self, image: Image.Image) -> tuple[bool, str]:
        """Checks EXIF metadata for signs of known editing software."""
        try:
            exif_data = image.getexif()
            if not exif_data:
                return False, "No EXIF data found."
                
            for tag_id, value in exif_data.items():
                tag = ExifTags.TAGS.get(tag_id, tag_id)
                if tag == "Software" or tag == "ProcessingSoftware":
                    software_name = str(value).lower()
                    for susp in self.suspicious_software:
                        if susp in software_name:
                            return True, f"Suspicious software detected: {value}"
            return False, "Metadata looks clean."
        except Exception as e:
            return False, f"Error reading metadata: {str(e)}"

    def check_ela(self, image: Image.Image) -> tuple[bool, str]:
        """
        Performs Error Level Analysis (ELA).
        Re-saves the image at a known quality and compares it to the original.
        High discrepancy might indicate tampering.
        """
        try:
            # Convert to RGB if not already
            if image.mode != 'RGB':
                image = image.convert('RGB')
                
            # Compress image to in-memory buffer
            buffer = io.BytesIO()
            image.save(buffer, 'JPEG', quality=self.quality)
            buffer.seek(0)
            compressed_image = Image.open(buffer)
            
            # Get absolute difference
            ela_image = ImageChops.difference(image, compressed_image)
            
            # Convert directly to numpy for unstretched analysis
            ela_np = np.array(ela_image)
            gray = cv2.cvtColor(ela_np, cv2.COLOR_RGB2GRAY)
            
            # Smooth to reduce uniform compression noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Detect anomalous regions
            median_val = np.median(blurred)
            max_val = np.max(blurred)
            std_val = np.std(blurred)
            
            diff_from_median = max_val - median_val
            
            print(f"ELA Analysis - median: {median_val:.2f}, max: {max_val}, std: {std_val:.2f}, diff: {diff_from_median:.2f}")

            # Safe thresholds for heavily compressed vs clean images
            if diff_from_median > self.threshold * 2.5 and std_val > 1.5:
                return True, f"High ELA variance detected (anomalous regions present, diff={diff_from_median:.2f})"
            else:
                return False, f"ELA variance within normal limits."
                
        except Exception as e:
            return False, f"ELA check failed: {str(e)}"
    def check_pdf(self, file_bytes: bytes) -> tuple[bool, str]:
        """
        Extracts raw text from PDF and checks for basic tampering evidence.
        """
        try:
            pdf_text = file_bytes.decode('latin1', errors='ignore')
            
            # Check for suspicious software in raw PDF components
            for susp in self.suspicious_software:
                if susp in pdf_text.lower():
                    return True, f"Suspicious PDF generator/editor software detected: {susp}"
                    
            # Check if CreationDate differs from ModDate
            creation_match = re.search(r'/CreationDate\s*\((.*?)\)', pdf_text)
            mod_match = re.search(r'/ModDate\s*\((.*?)\)', pdf_text)
            
            if creation_match and mod_match:
                creation_date = creation_match.group(1)
                mod_date = mod_match.group(1)
                if creation_date != mod_date:
                    return True, f"PDF modification date differs from creation date, indicating editing."
            
            return False, "PDF structure appears clean."
        except Exception as e:
            return False, f"Error reading PDF data: {str(e)}"

    def check_pdf_visuals(self, file_bytes: bytes) -> tuple[bool, str]:
        """
        Renders PDF pages to images and runs ELA to detect visual tampering (textboxes, markings).
        """
        try:
            pdf = fitz.open(stream=file_bytes, filetype="pdf")
            for i in range(len(pdf)):
                page = pdf[i]
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                ela_tampered, msg = self.check_ela(img)
                if ela_tampered:
                    return True, f"PDF Page {i+1} visually tampered: {msg}"
            return False, "PDF visual pages appear clean."
        except Exception as e:
            print(f"PDF Visual Check Error: {e}")
            return False, f"PDF visual check failed: {str(e)}"

    def is_certificate(self, image: Image.Image) -> tuple[bool, str]:
        """
        Uses heuristics like edge density to determine if an image 
        is likely a certificate or an assignment.
        """
        try:
            # Convert to OpenCV format
            open_cv_image = np.array(image.convert('RGB')) 
            open_cv_image = open_cv_image[:, :, ::-1].copy() # RGB to BGR
            
            gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
            
            # Check aspect ratio (width / height)
            h, w = gray.shape
            aspect_ratio = w / float(h)
            
            # Assignments are usually portrait, certificates are often landscape
            is_landscape = aspect_ratio > 1.05
            
            # Calculate edge density (text density proxy)
            edges = cv2.Canny(gray, 50, 150)
            area = float(w) * float(h)
            edge_density = np.sum(edges > 0) / area
            
            if not is_landscape and edge_density > 0.08:
                return False, f"Document looks like an assignment: portrait orientation and high density text ({edge_density:.3f})"
                
            return True, "Looks like a certificate structurally."
        except Exception as e:
            return True, f"Could not determine structure: {str(e)}"

    def verify(self, file_bytes: bytes) -> dict:
        """
        Runs all verifications on the image bytes.
        Returns a dictionary with tampering status and details.
        """
        doc_hash = self.get_document_hash(file_bytes)
        
        try:
            # -1. Deep Binary Check (catches PNGs generated by ChatGPT/AI and tampered PDFs)
            bin_tampered, bin_msg = self.check_binary_signatures(file_bytes)
            if bin_tampered:
                return {
                    "is_tampered": True,
                    "reason": bin_msg,
                    "doc_hash": doc_hash
                }

            # Check if it's a PDF
            if file_bytes.startswith(b'%PDF'):
                pdf_tampered, pdf_msg = self.check_pdf(file_bytes)
                if pdf_tampered:
                    return {
                        "is_tampered": True,
                        "reason": pdf_msg,
                        "doc_hash": doc_hash
                    }
                
                # Check visual PDF pages
                visual_tampered, visual_msg = self.check_pdf_visuals(file_bytes)
                if visual_tampered:
                    return {
                        "is_tampered": True,
                        "reason": visual_msg,
                        "doc_hash": doc_hash
                    }

                return {
                    "is_tampered": False,
                    "reason": "PDF Document: Passed PDF structure and visual validation tests.",
                    "doc_hash": doc_hash
                }
                
            # Try to open as image
            image = Image.open(io.BytesIO(file_bytes))
            
            # 0. Structural Check (Assignments vs Certificates)
            is_cert, struct_msg = self.is_certificate(image)
            if not is_cert:
                return {
                    "is_tampered": True,
                    "reason": struct_msg,
                    "doc_hash": doc_hash
                }
            
            # 1. Metadata check
            meta_tampered, meta_msg = self.check_metadata(image)
            
            if meta_tampered:
                return {
                    "is_tampered": True,
                    "reason": meta_msg,
                    "doc_hash": doc_hash
                }
                
            # 2. ELA check
            ela_tampered, ela_msg = self.check_ela(image)
            
            if ela_tampered:
                return {
                    "is_tampered": True,
                    "reason": ela_msg,
                    "doc_hash": doc_hash
                }
                
            return {
                "is_tampered": False,
                "reason": "Passed all tampering checks.",
                "doc_hash": doc_hash
            }
            
        except Exception as e:
            # If not an image or corrupted, we might consider it tampered or invalid.
            return {
                "is_tampered": True,
                "reason": f"Invalid or corrupted image: {str(e)}",
                "doc_hash": doc_hash
            }

# Singleton instance
_detector_instance = None

def get_tamper_detector():
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = TamperDetector(quality=90, threshold=10.0)
    return _detector_instance
