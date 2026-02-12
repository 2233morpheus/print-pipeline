"""Materials Database - Polymers, Metals, Composites"""

class Material:
    def __init__(self, name, category, density, cost_per_kg, tensile_strength, 
                 elongation, hardness, max_temp, pros, cons, best_for, 
                 print_temp_nozzle=None, print_temp_bed=None):
        self.name = name
        self.category = category
        self.density = density
        self.cost = cost_per_kg
        self.tensile = tensile_strength
        self.elongation = elongation
        self.hardness = hardness
        self.max_temp = max_temp
        self.pros = pros
        self.cons = cons
        self.best_for = best_for
        self.nozzle_temp = print_temp_nozzle
        self.bed_temp = print_temp_bed

MATERIALS = {
    "PLA": Material("PLA", "Thermoplastic", 1.24, 15, 50, 3.5, "Hard", 60,
        ["Easy", "Biodegradable", "Low warp"], ["Brittle", "Low temp"], 
        ["Prototypes", "Displays"], 200, 60),
    "PETG": Material("PETG", "Thermoplastic", 1.27, 20, 53, 50, "Medium", 80,
        ["Strong", "Good layer adhesion"], ["Hard to print", "Hygroscopic"],
        ["Functional parts", "Containers"], 230, 80),
    "ABS": Material("ABS", "Thermoplastic", 1.04, 18, 40, 20, "Medium", 100,
        ["High temp", "Strong"], ["Warping", "Enclosure needed"],
        ["Functional parts", "High temp"], 240, 100),
    "TPU": Material("TPU", "Elastomer", 1.21, 30, 46, 580, "Soft", 80,
        ["Flexible", "Durable"], ["Slow", "Direct drive needed"],
        ["Flex parts", "Gaskets"], 230, 60),
    "Nylon": Material("Nylon", "Thermoplastic", 1.14, 25, 85, 40, "Hard", 120,
        ["Very strong", "High temp"], ["Hygroscopic", "Difficult"],
        ["Mechanical parts", "Gears"], 250, 80),
    "ASA": Material("ASA", "Thermoplastic", 1.07, 22, 45, 15, "Medium", 85,
        ["UV resistant", "Outdoor"], ["Warping", "Enclosure needed"],
        ["Outdoor parts", "Signage"], 245, 105),
    "PC": Material("PC", "Thermoplastic", 1.20, 35, 65, 100, "Hard", 115,
        ["Strong", "Transparent"], ["Warping", "Difficult"],
        ["Protective", "Structural"], 300, 120),
    "Standard Resin": Material("Standard Resin", "Resin", 1.15, 20, 65, 6, "Hard", 70,
        ["High detail", "Smooth"], ["Brittle", "Toxic"],
        ["Miniatures", "Jewelry"], None, None),
    "Tough Resin": Material("Tough Resin", "Resin", 1.18, 30, 90, 40, "Medium", 80,
        ["Strong", "Flexible"], ["Expensive"], ["Functional"], None, None),
    "Aluminum": Material("Aluminum", "Metal", 2.70, 5, 310, 17, "Soft", 200,
        ["Light", "Corrosion proof"], ["Lower strength"],
        ["Brackets", "Frames"], None, None),
    "Stainless": Material("Stainless", "Metal", 8.00, 12, 520, 40, "Hard", 400,
        ["Corrosion proof", "Strong"], ["Heavy", "Expensive"],
        ["Medical", "Food"], None, None),
    "Carbon Fiber": Material("Carbon Fiber", "Composite", 1.40, 35, 100, 2.5, "Hard", 65,
        ["Stiff", "Light"], ["Brittle"], ["Aerospace", "Racing"], 210, 70),
}

def select_material(requirements):
    """Smart selector based on needs"""
    scores = {}
    for name, mat in MATERIALS.items():
        score = 0
        
        # Strength
        if requirements.get("strength") == "high" and mat.tensile > 80: score += 3
        elif requirements.get("strength") == "medium" and 40 < mat.tensile < 80: score += 2
        
        # Flexibility  
        if requirements.get("flexibility") == "flexible" and mat.elongation > 30: score += 2
        elif requirements.get("flexibility") == "rigid" and mat.elongation < 30: score += 2
        
        # Temperature
        if "temp" in requirements and mat.max_temp >= requirements["temp"]: score += 2
        
        # Cost
        if requirements.get("cost") == "cheap" and mat.cost < 20: score += 2
        
        scores[name] = score
    
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]

if __name__ == "__main__":
    print("Material selector ready!")
    result = select_material({"strength": "high", "temp": 100})
    for name, _ in result:
        print(f"  ✓ {name}")
