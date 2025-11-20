"""
Barcode scanning utility
Supports both webcam scanning and manual entry
"""
BARCODE_AVAILABLE = False
BARCODE_ERROR_MSG = None
pyzbar = None
cv2 = None

try:
    # Try importing pyzbar - this may fail if DLL is missing
    try:
        from pyzbar import pyzbar
        pyzbar_imported = True
    except (OSError, FileNotFoundError, ImportError, Exception) as e:
        # Check if it's a DLL-related error
        error_str = str(e).lower()
        pyzbar_imported = False
        if any(keyword in error_str for keyword in ["libzbar", "dll", "could not find module", ".dll"]):
            # DLL error during import
            BARCODE_AVAILABLE = False
            BARCODE_ERROR_MSG = (
                "ZBar DLL library not found.\n\n"
                "To enable barcode scanning:\n"
                "1. Download ZBar DLL files from:\n"
                "   https://github.com/mchehab/zbar/releases\n"
                "   or https://sourceforge.net/projects/zbar/files/\n"
                "2. Place libzbar-64.dll in one of these locations:\n"
                "   - Your Python Scripts folder\n"
                "   - C:\\Windows\\System32\\ (64-bit)\n"
                "   - Same folder as this application\n\n"
                "You can still use the system without barcode scanning."
            )
        else:
            # Other import error
            BARCODE_AVAILABLE = False
            BARCODE_ERROR_MSG = f"Barcode libraries not installed: {str(e)}\n\nInstall with: pip install pyzbar opencv-python"
    
    # If pyzbar imported successfully, try importing cv2
    if pyzbar_imported:
        try:
            import cv2
            import numpy as np
            BARCODE_AVAILABLE = True
        except ImportError as e:
            BARCODE_AVAILABLE = False
            if BARCODE_ERROR_MSG is None:
                BARCODE_ERROR_MSG = f"OpenCV not installed: {str(e)}\n\nInstall with: pip install opencv-python"
        
except Exception as e:
    # Catch any other unexpected errors
    if BARCODE_ERROR_MSG is None:
        BARCODE_AVAILABLE = False
        BARCODE_ERROR_MSG = f"Unexpected error: {str(e)}"


def scan_barcode_from_webcam():
    """Scan barcode from webcam"""
    if not BARCODE_AVAILABLE or pyzbar is None or cv2 is None:
        return None
    
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None
        
        print("Scanning barcode... Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Decode barcodes
            try:
                barcodes = pyzbar.decode(frame)
            except (OSError, FileNotFoundError) as e:
                # DLL error during decode
                cap.release()
                cv2.destroyAllWindows()
                raise e
            
            for barcode in barcodes:
                barcode_data = barcode.data.decode('utf-8')
                barcode_type = barcode.type
                
                # Draw rectangle and text
                (x, y, w, h) = barcode.rect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                text = f"{barcode_data} ({barcode_type})"
                cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX,
                           0.5, (0, 255, 0), 2)
                
                cap.release()
                cv2.destroyAllWindows()
                return barcode_data
            
            cv2.imshow('Barcode Scanner', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        return None
    except (OSError, FileNotFoundError) as e:
        # Re-raise DLL errors so they can be caught by the caller
        raise
    except Exception:
        return None


def scan_barcode_from_image(image_path: str):
    """Scan barcode from image file"""
    if not BARCODE_AVAILABLE or pyzbar is None or cv2 is None:
        return None
    
    try:
        image = cv2.imread(image_path)
        if image is None:
            return None
        
        barcodes = pyzbar.decode(image)
        if barcodes:
            return barcodes[0].data.decode('utf-8')
        return None
    except (OSError, FileNotFoundError):
        # DLL error - re-raise so caller can handle it
        raise
    except Exception:
        return None


def get_barcode_error_message():
    """Get error message if barcode scanning is not available"""
    return BARCODE_ERROR_MSG