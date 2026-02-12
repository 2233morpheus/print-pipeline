"""
Image Processor for G1 - Extract dimensions from photos
Uses ruler/scale calibration + edge detection
"""

import cv2
import numpy as np
from typing import Tuple, Optional

class DimensionExtractor:
    """Extract object dimensions from photos with ruler calibration"""
    
    def __init__(self, image_path: str, ruler_length_mm: float = 100):
        """
        Args:
            image_path: Path to photo
            ruler_length_mm: Actual length of ruler in photo (mm)
        """
        self.image = cv2.imread(image_path)
        if self.image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        self.original = self.image.copy()
        self.ruler_length_mm = ruler_length_mm
        self.pixels_per_mm = None
        self.calibration_valid = False
    
    def calibrate_ruler(self, ruler_region: Tuple[int, int, int, int] = None) -> bool:
        """
        Detect ruler in image and establish pixel-to-mm scale
        
        Args:
            ruler_region: (x, y, width, height) of ruler area, or None for auto-detect
        
        Returns:
            True if calibration successful
        """
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        
        if ruler_region is None:
            # Auto-detect ruler: look for straight horizontal/vertical line
            edges = cv2.Canny(gray, 50, 150)
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, minLineLength=50, maxLineGap=10)
            
            if lines is None or len(lines) == 0:
                print("Could not auto-detect ruler. Please provide ruler_region manually.")
                return False
            
            # Find longest horizontal line (likely the ruler)
            longest_line = max(lines, key=lambda l: abs(l[0][2] - l[0][0]) + abs(l[0][3] - l[0][1]))
            ruler_pixels = abs(longest_line[0][2] - longest_line[0][0]) or abs(longest_line[0][3] - longest_line[0][1])
        else:
            x, y, w, h = ruler_region
            ruler_region_img = gray[y:y+h, x:x+w]
            edges = cv2.Canny(ruler_region_img, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                print("No ruler found in specified region")
                return False
            
            largest = max(contours, key=cv2.contourArea)
            rect = cv2.boundingRect(largest)
            ruler_pixels = max(rect[2], rect[3])
        
        self.pixels_per_mm = ruler_pixels / self.ruler_length_mm
        self.calibration_valid = True
        print(f"✓ Calibration: {self.pixels_per_mm:.2f} pixels/mm")
        return True
    
    def extract_object_dimensions(self) -> Optional[Tuple[float, float, float]]:
        """
        Detect object edges and measure bounding box
        
        Returns:
            (width_mm, length_mm, approximate_depth_mm) or None if failed
        """
        if not self.calibration_valid:
            print("Must calibrate ruler first!")
            return None
        
        # Convert to HSV for better object detection
        hsv = cv2.cvtColor(self.image, cv2.COLOR_BGR2HSV)
        
        # Detect non-background (assumes light background)
        lower = np.array([0, 0, 0])
        upper = np.array([180, 50, 200])
        mask = cv2.inRange(hsv, lower, upper)
        
        # Morphological cleanup
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            print("No object detected")
            return None
        
        # Find largest contour (the object)
        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        
        # Convert to mm
        width_mm = w / self.pixels_per_mm
        length_mm = h / self.pixels_per_mm
        
        # Estimate depth: use shading analysis
        # Darker areas = curved/deep regions
        obj_region = self.image[y:y+h, x:x+w]
        gray_obj = cv2.cvtColor(obj_region, cv2.COLOR_BGR2GRAY)
        avg_brightness = np.mean(gray_obj)
        
        # Very rough heuristic: darker = deeper (coconut/shell)
        # depth ≈ inverse brightness * characteristic size
        if avg_brightness < 100:
            depth_factor = 0.6
        elif avg_brightness < 150:
            depth_factor = 0.4
        else:
            depth_factor = 0.2
        
        depth_mm = max(width_mm, length_mm) * depth_factor
        
        print(f"✓ Object detected:")
        print(f"  Width: {width_mm:.1f}mm")
        print(f"  Length: {length_mm:.1f}mm")
        print(f"  Estimated depth: {depth_mm:.1f}mm (rough estimate)")
        
        return (width_mm, length_mm, depth_mm)
    
    def estimate_depth_stereo(self, image_path2: str, baseline_mm: float) -> Optional[float]:
        """
        Estimate depth using two photos taken from different angles
        
        Args:
            image_path2: Second photo path
            baseline_mm: Distance between camera positions (mm)
        
        Returns:
            Estimated depth in mm
        """
        # This is a simplified stereopsis approach
        # Real implementation would require camera calibration + feature matching
        print("Multi-view depth estimation - requires camera calibration")
        print("For now: use shading-based estimate + user input")
        return None
    
    def export_measurements(self, output_path: str):
        """Save extracted dimensions to JSON"""
        if not self.calibration_valid:
            print("No calibration data")
            return
        
        # Draw bounding box on image
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest)
            cv2.rectangle(self.image, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        cv2.imwrite(output_path, self.image)
        print(f"Annotated image saved: {output_path}")

if __name__ == "__main__":
    print("Image processor module loaded. Usage:")
    print("  extractor = DimensionExtractor('photo.jpg', ruler_length_mm=100)")
    print("  extractor.calibrate_ruler()")
    print("  dims = extractor.extract_object_dimensions()")
