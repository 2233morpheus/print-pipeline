"""
Reinforcement Learning for 3D Printing
Agent learns optimal decisions from print history
"""

import numpy as np
from typing import Dict, Tuple

class PrintingAgent:
    """RL agent that learns from print outcomes"""
    
    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.9):
        self.lr = learning_rate
        self.gamma = discount_factor
        
        # Q-table: state -> action -> value
        self.q_table = {}
        
        # State/action space
        self.materials = ['PLA', 'PETG', 'ABS', 'TPU', 'Nylon']
        self.infills = [10, 15, 20, 25, 30]
        self.wall_counts = [2, 3, 4, 5, 6]
        self.layer_heights = [0.1, 0.15, 0.2, 0.3, 0.4]
        
        # Track print history
        self.print_history = []
        self.success_count = {mat: 0 for mat in self.materials}
        self.attempt_count = {mat: 0 for mat in self.materials}
    
    def state_key(self, design: Dict) -> str:
        """Create state representation from design"""
        material = design.get('material', 'PLA')
        infill = min(self.infills, key=lambda x: abs(x - design.get('infill_percent', 20)))
        walls = min(self.wall_counts, key=lambda x: abs(x - design.get('wall_count', 4)))
        layer_h = min(self.layer_heights, key=lambda x: abs(x - design.get('layer_height', 0.2)))
        
        return f"{material}_{infill}_{walls}_{layer_h}"
    
    def get_q_value(self, state: str, action: str) -> float:
        """Get Q-value for state-action pair"""
        if state not in self.q_table:
            self.q_table[state] = {}
        
        if action not in self.q_table[state]:
            self.q_table[state][action] = 0.5  # Initialize optimistic
        
        return self.q_table[state][action]
    
    def select_action_epsilon_greedy(self, state: str, epsilon: float = 0.1) -> str:
        """Select action using epsilon-greedy strategy"""
        if np.random.random() < epsilon:
            # Explore: random action
            return np.random.choice(self.materials)
        else:
            # Exploit: best action so far
            actions = {mat: self.get_q_value(state, mat) for mat in self.materials}
            return max(actions, key=actions.get)
    
    def update_q_value(self, state: str, action: str, reward: float, next_state: str):
        """Update Q-value based on reward (Q-learning)"""
        current_q = self.get_q_value(state, action)
        
        # Get max Q-value for next state
        next_actions = {mat: self.get_q_value(next_state, mat) for mat in self.materials}
        max_next_q = max(next_actions.values())
        
        # Q-learning update rule
        new_q = current_q + self.lr * (reward + self.gamma * max_next_q - current_q)
        self.q_table[state][action] = new_q
    
    def record_print(self, design: Dict, success: bool, quality_score: float = None):
        """Learn from a completed print"""
        state = self.state_key(design)
        action = design.get('material', 'PLA')
        
        # Update success tracking
        self.attempt_count[action] += 1
        if success:
            self.success_count[action] += 1
        
        # Reward function
        if success:
            reward = 0.5 + quality_score * 0.5 if quality_score else 1.0
        else:
            reward = -0.5  # Penalty for failure
        
        # Update Q-value
        next_state = state  # Simplified
        self.update_q_value(state, action, reward, next_state)
        
        # Log
        self.print_history.append({
            'state': state,
            'action': action,
            'success': success,
            'reward': reward
        })
    
    def get_success_rate(self, material: str) -> float:
        """Get learned success rate for material"""
        attempts = self.attempt_count.get(material, 0)
        if attempts == 0:
            return 0.5  # Unknown = 50%
        
        successes = self.success_count.get(material, 0)
        return successes / attempts
    
    def recommend_material(self, design: Dict) -> Tuple[str, float]:
        """Recommend material based on learned experience"""
        state = self.state_key(design)
        
        # Score each material by Q-value + success rate
        scores = {}
        for mat in self.materials:
            q_val = self.get_q_value(state, mat)
            success_rate = self.get_success_rate(mat)
            
            # Combine Q-value and empirical success rate
            score = 0.6 * q_val + 0.4 * success_rate
            scores[mat] = score
        
        best_material = max(scores, key=scores.get)
        confidence = scores[best_material]
        
        return best_material, min(confidence, 1.0)
    
    def learning_progress(self) -> Dict:
        """Show how much the agent has learned"""
        total_prints = len(self.print_history)
        successful = sum(1 for p in self.print_history if p['success'])
        
        return {
            'total_prints': total_prints,
            'successful_prints': successful,
            'success_rate': successful / total_prints if total_prints > 0 else 0,
            'materials_explored': len([m for m in self.materials if self.attempt_count[m] > 0]),
            'confidence': min(total_prints / 20, 1.0)  # Confident after 20 prints
        }

if __name__ == "__main__":
    print("✅ Reinforcement learning module ready\n")
    
    # Simulate print history
    agent = PrintingAgent()
    
    # Simulate 30 prints with different outcomes
    np.random.seed(42)
    for i in range(30):
        material = np.random.choice(['PLA', 'PETG', 'ABS'])
        design = {
            'material': material,
            'infill_percent': np.random.choice([15, 20, 25]),
            'wall_count': np.random.choice([3, 4, 5])
        }
        
        # PLA succeeds more often
        if material == 'PLA':
            success = np.random.random() > 0.2
        elif material == 'PETG':
            success = np.random.random() > 0.4
        else:
            success = np.random.random() > 0.6
        
        agent.record_print(design, success)
    
    # Show learning
    progress = agent.learning_progress()
    print(f"Learning Progress:")
    print(f"  Total prints: {progress['total_prints']}")
    print(f"  Successful: {progress['successful_prints']}")
    print(f"  Success rate: {progress['success_rate']:.1%}")
    print(f"  Confidence: {progress['confidence']:.1%}")
    
    # Recommend
    print(f"\nMaterial Success Rates (learned):")
    for mat in agent.materials:
        rate = agent.get_success_rate(mat)
        print(f"  {mat}: {rate:.1%}")
