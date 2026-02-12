"""
Stereo Vision for 3D Reconstruction
Extract depth from two photos taken from different angles
"""

import numpy as np
from typing import Tuple, Optional

class StereoGeometry:
    """Stereo camera geometry and triangulation"""
    
    def __init__(self, baseline_mm: float, focal_length_px: float, 
                 sensor_width_mm: float = 6.0):
        """
        Args:
            baseline_mm: Distance between camera positions (mm)
            focal_length_px: Camera focal length in pixels
            sensor_width_mm: Sensor width (mm, typical 6mm for mobile)
        """
        self.baseline = baseline_mm
        self.focal_length_px = focal_length_px
        self.sensor_width = sensor_width_mm
    
    def triangulate_point(self, x1_px: float, x2_px: float) -> Tuple[float, float]:
        """Triangulate a point from two views using disparity
        
        Args:
            x1_px: X coordinate in left image (pixels)
            x2_px: X coordinate in right image (pixels)
        
        Returns:
            (depth_mm, x_position_mm)
        """
        disparity_px = abs(x1_px - x2_px)
        
        if disparity_px < 1:
            return None, None
        
        # Depth = (baseline * focal_length) / disparity
        depth_mm = (self.baseline * self.focal_length_px) / disparity_px
        
        # X position (world coordinates)
        x_mm = (x1_px * self.baseline) / disparity_px
        
        return depth_mm, x_mm
    
    def disparity_to_depth(self, disparity_map: np.ndarray) -> np.ndarray:
        """Convert disparity map to depth map"""
        depth = np.zeros_like(disparity_map, dtype=float)
        
        valid = disparity_map > 0
        depth[valid] = (self.baseline * self.focal_length_px) / disparity_map[valid]
        
        return depth

class StereoMatcher:
    """Match features between stereo image pair (simplified)"""
    
    @staticmethod
    def simple_matching(left_image: np.ndarray, right_image: np.ndarray, 
                       window_size: int = 15, max_disparity: int = 100) -> np.ndarray:
        """Compute disparity map using block matching
        
        Args:
            left_image: Grayscale left image (numpy array)
            right_image: Grayscale right image
            window_size: Matching window size (pixels)
            max_disparity: Maximum search range (pixels)
        
        Returns:
            Disparity map (same size as images)
        """
        h, w = left_image.shape
        disparity_map = np.zeros((h, w), dtype=np.float32)
        
        half_w = window_size // 2
        
        for y in range(half_w, h - half_w):
            for x in range(half_w, w - half_w):
                # Extract window from left image
                left_window = left_image[y-half_w:y+half_w+1, x-half_w:x+half_w+1]
                
                best_disp = 0
                best_cost = float('inf')
                
                # Search for matching window in right image
                for d in range(1, min(max_disparity, x)):
                    if x - d >= half_w:
                        right_window = right_image[y-half_w:y+half_w+1, x-d-half_w:x-d+half_w+1]
                        
                        # Sum of squared differences
                        cost = np.sum((left_window - right_window) ** 2)
                        
                        if cost < best_cost:
                            best_cost = cost
                            best_disp = d
                
                disparity_map[y, x] = best_disp
        
        return disparity_map

class DepthToPointCloud:
    """Convert depth map to 3D point cloud"""
    
    @staticmethod
    def depth_to_3d(depth_map: np.ndarray, camera_matrix: np.ndarray) -> np.ndarray:
        """Convert depth map to XYZ point cloud
        
        Args:
            depth_map: Depth values (mm)
            camera_matrix: 3x3 camera intrinsic matrix
        
        Returns:
            N x 3 array of 3D points
        """
        h, w = depth_map.shape
        
        # Create pixel coordinates
        x, y = np.meshgrid(np.arange(w), np.arange(h))
        
        # Unproject to 3D
        fx = camera_matrix[0, 0]
        fy = camera_matrix[1, 1]
        cx = camera_matrix[0, 2]
        cy = camera_matrix[1, 2]
        
        Z = depth_map
        X = (x - cx) * Z / fx
        Y = (y - cy) * Z / fy
        
        # Stack into point cloud
        points = np.dstack([X, Y, Z])
        points = points.reshape(-1, 3)
        
        # Remove invalid points (Z=0)
        valid = points[:, 2] > 0
        points = points[valid]
        
        return points
    
    @staticmethod
    def poisson_surface_reconstruction(points: np.ndarray, normal_estimate: int = 20) -> np.ndarray:
        """Reconstruct surface from point cloud using Poisson method (simplified)
        
        Args:
            points: N x 3 array of 3D points
            normal_estimate: Number of neighbors for normal estimation
        
        Returns:
            Vertices of reconstructed surface
        """
        # Simplified: use convex hull as approximation
        # Real Poisson reconstruction would need more complex algorithm
        from scipy.spatial import ConvexHull
        
        try:
            hull = ConvexHull(points)
            return points[hull.vertices]
        except:
            return points

if __name__ == "__main__":
    print("✅ Stereo vision module ready")
    print("  - Stereo geometry (triangulation)")
    print("  - Block matching (disparity computation)")
    print("  - Point cloud generation")
    print("  - Surface reconstruction (Poisson approximation)")
