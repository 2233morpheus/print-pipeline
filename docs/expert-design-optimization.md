# Expert Design Optimization - ML-Based Material & Orientation Selection

## The Optimization Problem

Minimize: time + cost + defects
Subject to: strength ≥ required, dimensions within tolerance

## Material Selection ML

### Features (Input)
```
X = [
    strength_requirement,    # 0-1: low to high
    flexibility_needed,      # 0-1: rigid to flexible
    operating_temperature,   # °C
    surface_quality,        # 1-10
    budget,                 # €
    print_difficulty,       # 0-1: easy to hard
]
```

### Output
```
y = material_index  # PLA=0, PETG=1, ABS=2, TPU=3, Nylon=4
```

### Learning from History
```
P(material) = successes / total_prints

Example:
If PLA prints succeed 85% of time: P(PLA) = 0.85
If ABS succeeds 60% of time: P(ABS) = 0.60
→ Recommend PLA despite being "worse" on paper
```

### Decision Rule
```
score(material) = property_match * historical_success_rate
best = argmax(score)
```

## Orientation Optimization

### Objective Function

Score orientation by:
1. **Print time** - Proportional to Z height
   ```
   time_score = 1 / (height + constant)
   ```

2. **Support material** - Estimate from overhang angles
   ```
   support_score = (non-overhanging_faces / total_faces)
   ```

3. **Strength** - Layer alignment with expected loads
   ```
   if load is vertical:
       strength_score = abs(Z-component of orientation)
   ```

### Multi-Objective Optimization

Weighted sum:
```
score = w1*time_score + w2*support_score + w3*strength_score

Weights by priority:
- speed: [0.7, 0.2, 0.1]
- strength: [0.3, 0.2, 0.5]
- balanced: [0.4, 0.3, 0.3]
```

### Search Strategy
- Exhaustive: Test 100+ orientations (slow)
- Sampling: Random + grid (medium)
- Gradient descent: Follow best direction (fast, might miss global optimum)

Current implementation: **Sampling** (good balance)

## Cost Optimization

### Cost Components
```
Total_Cost = Material_Cost + Electricity + Labor_Cost + Failure_Risk

Where:
- Material_Cost = volume * density * cost_per_kg
- Electricity = print_time * power_consumption * cost_per_kwh
- Labor_Cost = post_processing_time * hourly_rate
- Failure_Risk = failure_probability * cost_to_reprint
```

### Time-Cost Trade-off
```
Infill % → affects strength AND print time

Higher infill:
  + Stronger
  + More reliable
  - Slower
  - More material cost

Recommendation: 
  - Stress-free parts: 10-15% (fast)
  - Typical parts: 20% (balanced)
  - High-stress parts: 30-50% (strong)
```

## Anisotropy & Layer Orientation

### FDM Anisotropy
Strength varies by direction:
```
σ_parallel (along layers) ≈ 50 MPa
σ_perpendicular (across layers) ≈ 30-35 MPa
```

### Optimal Orientation for Load
If force is vertical (Z):
- Print Z-up (layers horizontal) → good strength
- Print X-up (layers vertical) → poor strength

If force is in-plane (XY):
- Layers aligned with force → best
- Layers perpendicular → weak

## Machine Learning Model Selection

### Classification: Which Material?
- Decision Tree ✓ (interpretable, fast)
- SVM (robust, needs training data)
- Neural Network (flexible, overfits small data)
- **Current**: Rule-based with learned success rates

### Regression: Predict Print Time
- Linear regression (y = a*volume + b)
- Gradient boosting (handles nonlinearities)
- Neural network (flexible)
- **Current**: Empirical formula

### Recommendation: Collaborative Filtering
```
If similar print succeeded with material X:
    → Recommend X for new similar print
```

## Learning Loop

```
1. Print part with material M1, orientation O1
2. Measure success/failure + quality metrics
3. Record [features → outcome]
4. Update success_rate[M1]
5. Next similar design → higher confidence in M1
```

**Over time:** System gets smarter as it prints more!

## Practical Guidelines

### When to Trust ML Recommendations
- ✓ After 10+ prints in category
- ✓ Similar parts (same size, material)
- ✓ No unusual requirements

### When to Override
- ✗ Very different part (ML extrapolates poorly)
- ✗ New material untested
- ✗ Safety-critical application (use conservative design)

## Implementation Roadmap

### Phase 1 (Current)
✓ Material scoring (rules + success rate)
✓ Orientation sampling
✓ Cost calculator

### Phase 2
- [ ] SVM classifier for material
- [ ] Neural net for print time prediction
- [ ] Genetic algorithm for orientation (better than sampling)

### Phase 3
- [ ] Reinforcement learning (active learning from failures)
- [ ] Bayesian optimization (smart search)
- [ ] Multi-objective Pareto frontier

## Code Example

```python
from lib.design_optimizer import PrintDatabase, MaterialSelector, OrientationOptimizer

# Build history
db = PrintDatabase()
db.record_print({
    'material': 'PLA',
    'orientation': [0, 0, 1],
    'success': True,
    'time_hours': 5.2,
    'cost_eur': 0.85
})

# Recommend for new print
selector = MaterialSelector(db)
material, confidence = selector.recommend_material({
    'strength_needed': 'medium',
    'budget': 'cheap'
})
print(f"Use {material} (confidence: {confidence:.1%})")

# Find best orientation
bounds = [[0,0,0], [100,100,50]]
orient, score = OrientationOptimizer.find_best_orientation(
    bounds, 
    priority='balanced'
)
print(f"Print with {orient} (score: {score:.2f})")
```

## References

- Reinforcement learning for adaptive slicing (research papers)
- Bayesian optimization (Hyperopt library)
- Design of experiments (DOE, response surface methodology)
- ML for CAM (computer-aided manufacturing)

