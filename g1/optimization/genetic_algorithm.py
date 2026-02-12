"""
Genetic Algorithm for Optimal Print Orientation
Better than random sampling - evolved solutions
"""

import numpy as np
from typing import List, Tuple

class GAOptimizer:
    """Genetic Algorithm for multi-objective optimization"""
    
    def __init__(self, population_size: int = 50, generations: int = 20, 
                 mutation_rate: float = 0.1):
        self.pop_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
    
    def random_orientation(self) -> np.ndarray:
        """Generate random unit vector (3D orientation)"""
        # Uniform on sphere: theta, phi
        theta = np.random.uniform(0, 2 * np.pi)
        phi = np.arccos(np.random.uniform(-1, 1))
        
        x = np.sin(phi) * np.cos(theta)
        y = np.sin(phi) * np.sin(theta)
        z = np.cos(phi)
        
        return np.array([x, y, z])
    
    def fitness(self, orientation: np.ndarray, mesh_bounds: np.ndarray, 
                priority: str = 'balanced') -> float:
        """Evaluate fitness of an orientation"""
        dims = mesh_bounds[1] - mesh_bounds[0]
        height = np.dot(dims, orientation)
        
        # Metrics
        height_score = 1 / (height + 10)
        support_score = 0.5  # Approximation
        strength_score = abs(orientation[2])
        
        # Weighted by priority
        if priority == 'speed':
            return 0.7 * height_score + 0.3 * support_score
        elif priority == 'strength':
            return 0.3 * height_score + 0.7 * strength_score
        else:  # balanced
            return 0.4 * height_score + 0.3 * support_score + 0.3 * strength_score
    
    def mutate(self, orientation: np.ndarray, severity: float = 0.2) -> np.ndarray:
        """Mutate orientation (small random change)"""
        # Add small random perturbation
        perturbation = np.random.normal(0, severity, 3)
        mutated = orientation + perturbation
        
        # Renormalize
        mutated = mutated / (np.linalg.norm(mutated) + 1e-6)
        return mutated
    
    def crossover(self, parent1: np.ndarray, parent2: np.ndarray) -> np.ndarray:
        """Combine two orientations"""
        # Linear interpolation (blending)
        alpha = np.random.uniform(0, 1)
        child = alpha * parent1 + (1 - alpha) * parent2
        
        # Renormalize
        child = child / (np.linalg.norm(child) + 1e-6)
        return child
    
    def optimize(self, mesh_bounds: np.ndarray, priority: str = 'balanced') -> Tuple[np.ndarray, float, List]:
        """Run genetic algorithm
        
        Returns:
            (best_orientation, best_fitness, fitness_history)
        """
        # Initialize population
        population = [self.random_orientation() for _ in range(self.pop_size)]
        fitness_history = []
        
        best_orientation = None
        best_fitness = -1
        
        for gen in range(self.generations):
            # Evaluate fitness
            fitnesses = [self.fitness(ind, mesh_bounds, priority) for ind in population]
            
            # Track best
            gen_best_idx = np.argmax(fitnesses)
            gen_best_fitness = fitnesses[gen_best_idx]
            
            if gen_best_fitness > best_fitness:
                best_fitness = gen_best_fitness
                best_orientation = population[gen_best_idx].copy()
            
            fitness_history.append(gen_best_fitness)
            
            # Selection (tournament)
            new_population = []
            for _ in range(self.pop_size):
                # Tournament: pick 3 random, keep best
                tournament_idx = np.random.choice(self.pop_size, 3)
                tournament_fits = [fitnesses[i] for i in tournament_idx]
                winner_idx = tournament_idx[np.argmax(tournament_fits)]
                new_population.append(population[winner_idx].copy())
            
            # Mutation + Crossover
            next_generation = []
            for i in range(self.pop_size):
                # Crossover
                parent1 = new_population[i]
                parent2 = new_population[np.random.randint(0, self.pop_size)]
                child = self.crossover(parent1, parent2)
                
                # Mutation
                if np.random.random() < self.mutation_rate:
                    child = self.mutate(child)
                
                next_generation.append(child)
            
            population = next_generation
        
        return best_orientation, best_fitness, fitness_history

if __name__ == "__main__":
    print("✅ Genetic algorithm optimizer ready")
    
    # Test
    ga = GAOptimizer(population_size=30, generations=10)
    bounds = np.array([[0, 0, 0], [100, 100, 50]])
    
    best_orient, best_fit, history = ga.optimize(bounds, priority='balanced')
    
    print(f"Best orientation: {best_orient}")
    print(f"Best fitness: {best_fit:.3f}")
    print(f"Fitness evolution: {[f'{h:.3f}' for h in history[-3:]]}")
