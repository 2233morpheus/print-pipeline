"""
Simplified Image Processor - No OpenCV (libGL not available)
Uses PIL + numpy instead
"""

from PIL import Image
import numpy as np
from typing import Tuple, Optional

class SimpleDimensionExtractor:
    """Extract dimensions without OpenCV dependency"""
    
    def __init__(self, image_path: str, ruler_length_mm: float = 100):
        self.image = Image.open(image_path).convert("RGB")
        self.image_array = np.array(self.image)
        self.ruler_length_mm = ruler_length_mm
        self.pixels_per_mm = None
        self.calibration_valid = False
    
    def calibrate_manual(self, ruler_pixel_length: int):
        """Manual calibration: specify ruler length in pixels"""
        self.pixels_per_mm = ruler_pixel_length / self.ruler_length_mm
        self.calibration_valid = True
        print(f"✓ Manual calibration: {self.pixels_per_mm:.2f} pixels/mm")
        return True
    
    def extract_dimensions_interactive(self) -> Optional[Tuple[float, float, float]]:
        """Interactive mode: user specifies object bounds"""
        if not self.calibration_valid:
            print("Must calibrate first!")
            return None
        
        h, w, _ = self.image_array.shape
        print(f"Image size: {w} x {h} pixels")
        print("For accurate results: manually measure object in pixels, then use apply_measurements()")
        return None
    
    def apply_measurements(self, pixel_width: int, pixel_height: int, pixel_depth: int) -> Tuple[float, float, float]:
        """Apply manually measured pixel dimensions"""
        mm_width = pixel_width / self.pixels_per_mm
        mm_height = pixel_height / self.pixels_per_mm
        mm_depth = pixel_depth / self.pixels_per_mm
        
        return (mm_width, mm_height, mm_depth)
    
    def grayscale_brightness(self) -> float:
        """Get average brightness (for depth estimation)"""
        gray = np.dot(self.image_array[...,:3], [0.299, 0.587, 0.114])
        return np.mean(gray)

if __name__ == "__main__":
    print("✅ Simple image processor (PIL-based, no OpenCV/libGL needed)")
