"""
Genetic Algorithm for Optimal Print Orientation - Enhanced with numerical improvements

Improvements:
- RNG seeding for reproducibility
- Convergence criteria and early stopping
- Diversity maintenance to prevent premature convergence
- Better normalization and numerical stability
- Elitism and adaptive mutation
"""

import numpy as np
import logging
from typing import List, Tuple, Optional

logger = logging.getLogger("GAOptimizer")

class GAOptimizer:
    """
    Genetic Algorithm for multi-objective optimization with enhanced numerics.
    
    Features:
    - Proper RNG seeding
    - Convergence detection
    - Diversity maintenance
    - Adaptive mutation
    - Elitism
    """
    
    def __init__(self, population_size: int = 50, generations: int = 20,
                 mutation_rate: float = 0.1, seed: Optional[int] = None,
                 elite_fraction: float = 0.1, diversity_threshold: float = 0.95):
        """
        Initialize GA optimizer.
        
        Args:
            population_size: Number of individuals in population
            generations: Maximum number of generations
            mutation_rate: Initial mutation rate
            seed: Random seed for reproducibility (None = random)
            elite_fraction: Fraction of population to preserve (elitism)
            diversity_threshold: Threshold for diversity-based early stopping
        """
        self.pop_size = population_size
        self.max_generations = generations
        self.initial_mutation_rate = mutation_rate
        self.mutation_rate = mutation_rate
        self.elite_fraction = elite_fraction
        self.elite_size = max(1, int(population_size * elite_fraction))
        self.diversity_threshold = diversity_threshold
        
        # RNG seeding for reproducibility
        if seed is not None:
            np.random.seed(seed)
            logger.info(f"GA seeded with {seed} for reproducibility")
        
        # Convergence tracking
        self.convergence_patience = 5  # Stop if no improvement for N generations
        self.generations_no_improvement = 0
        self.fitness_history = []
        self.diversity_history = []
    
    def random_orientation(self) -> np.ndarray:
        """
        Generate random unit vector (3D orientation) with numerical stability.
        
        Uses uniform distribution on sphere via spherical coordinates.
        
        Returns:
            Normalized 3D unit vector
        """
        # Uniform on sphere: theta ∈ [0, 2π), phi ∈ [0, π]
        theta = np.random.uniform(0, 2 * np.pi)
        phi = np.arccos(np.random.uniform(-1, 1))
        
        # Convert spherical to Cartesian
        x = np.sin(phi) * np.cos(theta)
        y = np.sin(phi) * np.sin(theta)
        z = np.cos(phi)
        
        orientation = np.array([x, y, z])
        
        # Verify normalization
        norm = np.linalg.norm(orientation)
        if abs(norm - 1.0) > 1e-10:
            logger.warning(f"Orientation norm {norm} not 1.0, renormalizing")
            orientation = orientation / (norm + 1e-16)
        
        return orientation
    
    def fitness(self, orientation: np.ndarray, mesh_bounds: np.ndarray,
                priority: str = 'balanced') -> float:
        """
        Evaluate fitness of an orientation.
        
        Args:
            orientation: Normalized 3D unit vector
            mesh_bounds: [[x_min, y_min, z_min], [x_max, y_max, z_max]]
            priority: 'speed', 'strength', or 'balanced'
            
        Returns:
            Fitness score (higher is better)
        """
        try:
            # Validate inputs
            if not isinstance(orientation, np.ndarray) or orientation.shape != (3,):
                return -np.inf
            
            if not isinstance(mesh_bounds, np.ndarray) or mesh_bounds.shape != (2, 3):
                return -np.inf
            
            # Compute print height in this orientation
            dims = mesh_bounds[1] - mesh_bounds[0]
            
            # Clamp to avoid numerical issues
            dims = np.clip(np.abs(dims), 1e-6, 1e6)
            
            # Height is the projection onto orientation vector
            height = np.abs(np.dot(dims, orientation))
            
            # Prevent division by zero
            height = max(height, 1e-6)
            
            # Metrics
            # Speed metric: lower height = faster print
            height_score = 1.0 / (height + 1.0)  # Avoid division by zero
            
            # Support metric (simplified): measure overhang tendency
            # Orientation parallel to XY (Z component near 0) = many overhangs
            support_metric = np.abs(orientation[2])  # Z component
            support_score = support_metric  # Higher Z = less support needed
            
            # Strength metric: prints are strongest along Z (layer direction)
            # So we prefer Z orientation
            strength_score = np.abs(orientation[2])
            
            # Weighted combination based on priority
            if priority == 'speed':
                fitness = 0.8 * height_score + 0.2 * support_score
            elif priority == 'strength':
                fitness = 0.3 * height_score + 0.7 * strength_score
            elif priority == 'balanced':
                fitness = 0.35 * height_score + 0.25 * support_score + 0.40 * strength_score
            else:
                fitness = 0.35 * height_score + 0.25 * support_score + 0.40 * strength_score
            
            # Ensure fitness is a valid number
            if not np.isfinite(fitness):
                logger.warning(f"Non-finite fitness {fitness} for orientation {orientation}")
                return 0.0
            
            return float(fitness)
        
        except Exception as e:
            logger.error(f"Fitness computation failed: {e}")
            return 0.0
    
    def mutate(self, orientation: np.ndarray, severity: float = 0.2) -> np.ndarray:
        """
        Mutate orientation with numerical stability.
        
        Uses small Gaussian perturbation and renormalization.
        
        Args:
            orientation: Current orientation vector
            severity: Standard deviation of perturbation
            
        Returns:
            Mutated orientation vector
        """
        try:
            # Small random perturbation
            perturbation = np.random.normal(0, severity, 3)
            
            # Add to orientation
            mutated = orientation + perturbation
            
            # Renormalize with numerical stability
            norm = np.linalg.norm(mutated)
            if norm < 1e-10:
                # If norm is too small, use original and add smaller perturbation
                logger.debug("Mutation resulted in near-zero norm, regenerating")
                return self.random_orientation()
            
            mutated = mutated / norm
            
            # Verify result is valid
            if not np.all(np.isfinite(mutated)):
                logger.warning("Mutated orientation contains NaN/Inf, using original")
                return orientation.copy()
            
            return mutated
        
        except Exception as e:
            logger.error(f"Mutation failed: {e}")
            return orientation.copy()
    
    def crossover(self, parent1: np.ndarray, parent2: np.ndarray) -> np.ndarray:
        """
        Combine two orientations via linear interpolation with numerical stability.
        
        Args:
            parent1: First parent orientation
            parent2: Second parent orientation
            
        Returns:
            Child orientation
        """
        try:
            # Random blend factor
            alpha = np.random.uniform(0, 1)
            
            # Linear interpolation (convex combination)
            child = alpha * parent1 + (1 - alpha) * parent2
            
            # Renormalize with numerical stability
            norm = np.linalg.norm(child)
            if norm < 1e-10:
                # If blend results in near-zero, use one parent randomly
                return parent1.copy() if np.random.random() < 0.5 else parent2.copy()
            
            child = child / norm
            
            if not np.all(np.isfinite(child)):
                logger.warning("Crossover resulted in invalid child, using parent")
                return parent1.copy()
            
            return child
        
        except Exception as e:
            logger.error(f"Crossover failed: {e}")
            return parent1.copy()
    
    def compute_population_diversity(self, population: List[np.ndarray]) -> float:
        """
        Compute population diversity (0 = all same, 1 = maximum diversity).
        
        Uses pairwise angular distance between orientations.
        
        Args:
            population: List of orientation vectors
            
        Returns:
            Diversity score (0-1)
        """
        if len(population) < 2:
            return 1.0
        
        try:
            # Compute pairwise angular distances
            distances = []
            for i in range(len(population)):
                for j in range(i+1, len(population)):
                    # Angular distance on sphere (0 to π)
                    dot_product = np.clip(np.dot(population[i], population[j]), -1, 1)
                    angular_dist = np.arccos(dot_product)
                    distances.append(angular_dist)
            
            if not distances:
                return 1.0
            
            # Normalize to [0, 1] (max angular distance is π)
            avg_distance = np.mean(distances)
            diversity = avg_distance / np.pi
            
            return float(np.clip(diversity, 0, 1))
        
        except Exception as e:
            logger.debug(f"Diversity computation failed: {e}")
            return 0.5  # Return neutral value
    
    def optimize(self, mesh_bounds: np.ndarray, priority: str = 'balanced') -> \
            Tuple[np.ndarray, float, List, dict]:
        """
        Run genetic algorithm with convergence monitoring.
        
        Args:
            mesh_bounds: [[x_min, y_min, z_min], [x_max, y_max, z_max]]
            priority: 'speed', 'strength', or 'balanced'
            
        Returns:
            (best_orientation, best_fitness, fitness_history, convergence_info)
        """
        logger.info(f"Starting GA: pop_size={self.pop_size}, "
                   f"max_gen={self.max_generations}, priority={priority}")
        
        # Initialize population
        population = [self.random_orientation() for _ in range(self.pop_size)]
        
        best_orientation = None
        best_fitness = -np.inf
        self.fitness_history = []
        self.diversity_history = []
        self.generations_no_improvement = 0
        
        for generation in range(self.max_generations):
            try:
                # Evaluate fitness
                fitnesses = np.array([self.fitness(ind, mesh_bounds, priority)
                                     for ind in population])
                
                # Track best this generation
                gen_best_idx = np.argmax(fitnesses)
                gen_best_fitness = fitnesses[gen_best_idx]
                
                # Update global best
                if gen_best_fitness > best_fitness:
                    best_fitness = gen_best_fitness
                    best_orientation = population[gen_best_idx].copy()
                    self.generations_no_improvement = 0
                else:
                    self.generations_no_improvement += 1
                
                # Compute diversity
                diversity = self.compute_population_diversity(population)
                
                self.fitness_history.append(best_fitness)
                self.diversity_history.append(diversity)
                
                logger.debug(f"Gen {generation}: fitness={best_fitness:.4f}, "
                           f"diversity={diversity:.4f}")
                
                # Check convergence criteria
                if self.generations_no_improvement >= self.convergence_patience:
                    logger.info(f"No improvement for {self.convergence_patience} "
                               f"generations. Stopping at generation {generation}")
                    break
                
                if diversity < (1.0 - self.diversity_threshold):
                    logger.info(f"Population converged (diversity={diversity:.4f}). "
                               f"Stopping at generation {generation}")
                    break
                
                # Selection (tournament)
                new_population = []
                for _ in range(self.pop_size - self.elite_size):
                    # Tournament: select best of k random individuals
                    tournament_size = max(2, self.pop_size // 10)
                    tournament_idx = np.random.choice(self.pop_size, tournament_size)
                    tournament_fits = [fitnesses[i] for i in tournament_idx]
                    winner_idx = tournament_idx[np.argmax(tournament_fits)]
                    new_population.append(population[winner_idx].copy())
                
                # Elitism: keep best individuals
                elite_indices = np.argsort(fitnesses)[-self.elite_size:]
                for idx in elite_indices:
                    new_population.append(population[idx].copy())
                
                # Mutation + Crossover
                next_generation = []
                for i in range(self.pop_size):
                    if i < self.pop_size - self.elite_size:
                        # Crossover
                        parent1 = new_population[i]
                        parent2 = new_population[np.random.randint(0, len(new_population))]
                        child = self.crossover(parent1, parent2)
                        
                        # Adaptive mutation: increase if converging too fast
                        mutation_severity = self.initial_mutation_rate
                        if diversity < 0.3:
                            mutation_severity *= 2  # Boost diversity
                        
                        # Mutation
                        if np.random.random() < self.mutation_rate:
                            child = self.mutate(child, mutation_severity)
                        
                        next_generation.append(child)
                    else:
                        # Keep elite unchanged
                        next_generation.append(new_population[i].copy())
                
                population = next_generation
            
            except Exception as e:
                logger.error(f"Error in generation {generation}: {e}")
                continue
        
        convergence_info = {
            "generations_run": generation + 1,
            "generations_no_improvement": self.generations_no_improvement,
            "converged": self.generations_no_improvement >= self.convergence_patience,
            "final_diversity": self.diversity_history[-1] if self.diversity_history else 0,
            "fitness_improvement": (self.fitness_history[-1] - self.fitness_history[0]
                                   if self.fitness_history else 0),
        }
        
        logger.info(f"GA complete: best_fitness={best_fitness:.4f}, "
                   f"generations={convergence_info['generations_run']}, "
                   f"converged={convergence_info['converged']}")
        
        if best_orientation is None:
            best_orientation = self.random_orientation()
        
        return best_orientation, best_fitness, self.fitness_history, convergence_info


def test_ga_optimizer():
    """Test GA optimizer."""
    logging.basicConfig(level=logging.INFO)
    
    try:
        ga = GAOptimizer(population_size=30, generations=20, seed=42)
        bounds = np.array([[0, 0, 0], [100, 100, 50]])
        
        best_orient, best_fit, history, conv_info = ga.optimize(bounds, priority='balanced')
        
        logger.info(f"✅ Best orientation: {best_orient}")
        logger.info(f"✅ Best fitness: {best_fit:.4f}")
        logger.info(f"✅ Convergence info: {conv_info}")
        
        return True
    
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return False


if __name__ == "__main__":
    success = test_ga_optimizer()
    print("\n✅ GA Optimizer module ready (numerical enhancements applied)" if success
          else "❌ Test failed")
