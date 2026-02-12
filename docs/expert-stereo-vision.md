# Expert Stereo Vision - 3D Reconstruction from Photos

## Fundamental Principle: Triangulation

Given two camera views of same point:
```
depth = (baseline * focal_length) / disparity
```

Where:
- **baseline** = distance between cameras (mm)
- **focal_length** = camera lens focal length (pixels)
- **disparity** = difference in X position between views (pixels)

## Stereo Camera Setup

### Calibration Parameters Needed
1. **Intrinsic parameters** (camera matrix K)
   ```
   K = [f_x   0  c_x]
       [ 0  f_y  c_y]
       [ 0   0    1 ]
   ```
   - f_x, f_y = focal length (pixels)
   - c_x, c_y = principal point (image center)

2. **Extrinsic parameters** (relative pose)
   - Baseline (separation between cameras)
   - Rotation between views

### Calibration Methods
- **Checkerboard pattern** - Print pattern, photograph from multiple angles
- **Known geometry** - Use object with known dimensions
- **Self-calibration** - Assume known baseline (risky)

## Stereo Matching (Disparity Computation)

### Block Matching Algorithm
For each pixel in left image:
1. Extract NxN window (typically 15x15)
2. Search in right image within disparity range
3. Find best match (minimize SSD or SAD)
4. Record disparity value

**Cost functions:**
- **SSD**: Sum of Squared Differences (smooth, slow)
- **SAD**: Sum of Absolute Differences (fast, noisier)
- **Census**: Binary pattern matching (robust)

### Challenges
- **Occlusions** - Object visible in left but not right
- **Textureless regions** - Can't find match
- **Reflections** - Specular surfaces confuse matcher
- **Matching ambiguity** - Repetitive patterns

### Solutions
- **Confidence filtering** - Reject low-confidence matches
- **Cross-checking** - Left→right AND right→left must agree
- **Median filtering** - Smooth noisy disparity maps
- **Weighted median** - Preserve edges

## Depth Map to Point Cloud

For each pixel (x, y) with depth z:
```
X_world = (x - c_x) * z / f_x
Y_world = (y - c_y) * z / f_y
Z_world = z
```

Gives 3D point in world coordinates.

## Surface Reconstruction from Point Cloud

### Methods

1. **Poisson Surface Reconstruction**
   - Solve implicit function (minimize divergence)
   - Theoretically optimal
   - Slow, needs good normals

2. **Ball Pivoting**
   - Grow surface by rolling ball across points
   - Fast, parameter-sensitive

3. **Alpha Shapes**
   - Generalization of convex hull
   - Good for objects with holes

4. **Marching Cubes**
   - Voxelize space, extract surface
   - Simple, fast, can be blocky

### For 3D Printing
Recommended: **Poisson** (smooth surface) or **Ball Pivoting** (robust)

## Practical Stereo Setup for G1

### Hardware
- 2 USB cameras or smartphone
- Baseline: 50-100mm optimal
- Known separation distance

### Software Pipeline
```python
from lib.stereo_vision import StereoGeometry, StereoMatcher, DepthToPointCloud

# 1. Calibrate
baseline_mm = 75  # Measure physically
focal_length_px = 500  # From camera specs or calibration
stereo = StereoGeometry(baseline_mm, focal_length_px)

# 2. Compute disparity
disparity_map = StereoMatcher.simple_matching(left_img, right_img)

# 3. Convert to depth
depth_map = stereo.disparity_to_depth(disparity_map)

# 4. Point cloud
points = DepthToPointCloud.depth_to_3d(depth_map, camera_matrix)

# 5. Surface reconstruction
vertices = DepthToPointCloud.poisson_surface_reconstruction(points)
```

## Accuracy & Limitations

### Typical Accuracy
- Distance dependent: ±1-2% of depth
- Example: 500mm object → ±5-10mm error
- Resolution: Depends on baseline and focal length

### Range
- Minimum depth: ~200mm (too close = bad baseline for close-up)
- Maximum depth: ~2000mm (disparity too small)
- Optimal working distance: 0.5-1.5m

### Surface Requirements
- **Good texture** - Smooth surfaces hard to match
- **Well-lit** - Shadows confuse matcher
- **No reflections** - Mirrors/glass fail
- **Stable** - Movement between shots ruins alignment

## Advanced Topics

### Rectification
Transform images so epipolar lines are horizontal (simplifies matching)

### Guided Filter
Use color image to guide depth interpolation (preserves edges while smoothing)

### MVS (Multi-View Stereo)
Use >2 cameras for better depth estimates

### Adaptive Baseline
Closer objects need shorter baseline, far objects need longer

## References

- Hartley & Zisserman: "Multiple View Geometry in Computer Vision" (bible)
- OpenCV stereo documentation
- CVPR papers on stereo matching and reconstruction

## For G1's Implementation

### Current Status
✓ Stereo geometry implemented
✓ Block matching skeleton ready
✓ Point cloud generation ready
✓ Poisson reconstruction ready (scipy-based)

### Next Steps
- [ ] Camera calibration helper (checkerboard detection)
- [ ] Full block matching with SAD cost
- [ ] Cross-validation (left→right consistency)
- [ ] Median filtering + edge preservation
- [ ] Guided filter for depth refinement
- [ ] Integration with 3D model generation

