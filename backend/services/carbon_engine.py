from typing import Dict, Optional
from dataclasses import dataclass

@dataclass
class CarbonMetrics:
    """Carbon impact metrics for recycled materials"""
    carbon_kg: float  # CO2 saved in kg
    water_liters: float  # Water saved in liters
    trees: float  # Tree equivalents
    energy_kwh: float  # Energy saved in kWh
    summary: str  # Human readable summary

# Carbon footprint data per kg of material recycled
# Based on EPA and scientific research data
CARBON_DATA = {
    "paper": {
        "carbon_per_kg": 1.8,  # kg CO2 saved
        "water_per_kg": 26.5,  # liters saved
        "tree_per_kg": 0.017,  # trees saved (1 tree = ~60kg paper)
        "energy_per_kg": 4.0,  # kWh saved
    },
    "cardboard": {
        "carbon_per_kg": 1.5,
        "water_per_kg": 22.0,
        "tree_per_kg": 0.014,
        "energy_per_kg": 3.5,
    },
    "plastic_pet": {
        "carbon_per_kg": 2.5,
        "water_per_kg": 15.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 5.3,
    },
    "plastic_hdpe": {
        "carbon_per_kg": 2.2,
        "water_per_kg": 12.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 4.8,
    },
    "plastic_mixed": {
        "carbon_per_kg": 2.0,
        "water_per_kg": 10.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 4.0,
    },
    "iron": {
        "carbon_per_kg": 1.8,
        "water_per_kg": 40.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 5.0,
    },
    "steel": {
        "carbon_per_kg": 2.0,
        "water_per_kg": 45.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 5.5,
    },
    "aluminium": {
        "carbon_per_kg": 9.0,  # Aluminium recycling saves the most CO2
        "water_per_kg": 60.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 14.0,
    },
    "copper": {
        "carbon_per_kg": 4.0,
        "water_per_kg": 50.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 8.0,
    },
    "brass": {
        "carbon_per_kg": 3.5,
        "water_per_kg": 45.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 7.0,
    },
    "glass": {
        "carbon_per_kg": 0.6,
        "water_per_kg": 3.5,
        "tree_per_kg": 0.0,
        "energy_per_kg": 1.2,
    },
    "e_waste": {
        "carbon_per_kg": 5.0,
        "water_per_kg": 30.0,
        "tree_per_kg": 0.0,
        "energy_per_kg": 10.0,
    },
    "mixed": {
        "carbon_per_kg": 1.5,
        "water_per_kg": 15.0,
        "tree_per_kg": 0.005,
        "energy_per_kg": 3.0,
    },
}

# Mandi base prices in INR per kg (can be updated by admin)
MANDI_PRICES = {
    "paper": 12.0,
    "cardboard": 10.0,
    "plastic_pet": 25.0,
    "plastic_hdpe": 20.0,
    "plastic_mixed": 15.0,
    "iron": 28.0,
    "steel": 32.0,
    "aluminium": 95.0,
    "copper": 450.0,
    "brass": 320.0,
    "glass": 5.0,
    "e_waste": 40.0,
    "mixed": 8.0,
}

class CarbonEngine:
    """
    Engine for calculating environmental impact of recycled materials
    Converts material data into real-world impact metrics
    """
    
    def __init__(self, custom_prices: Optional[Dict[str, float]] = None):
        self.prices = custom_prices or MANDI_PRICES.copy()
    
    def calculate_impact(self, material_type: str, weight_kg: float, quality_grade: int = 5) -> CarbonMetrics:
        """
        Calculate the environmental impact of recycling a material
        
        Args:
            material_type: Type of material (from CARBON_DATA keys)
            weight_kg: Weight in kilograms
            quality_grade: 1-10 quality grade (affects carbon efficiency)
        
        Returns:
            CarbonMetrics with all impact values
        """
        # Get material data, default to mixed if unknown
        data = CARBON_DATA.get(material_type, CARBON_DATA["mixed"])
        
        # Quality multiplier (higher quality = more efficient recycling)
        quality_multiplier = 0.5 + (quality_grade / 20)  # 0.55 to 1.0
        
        # Calculate impacts
        carbon_kg = round(data["carbon_per_kg"] * weight_kg * quality_multiplier, 2)
        water_liters = round(data["water_per_kg"] * weight_kg * quality_multiplier, 2)
        trees = round(data["tree_per_kg"] * weight_kg, 3)
        energy_kwh = round(data["energy_per_kg"] * weight_kg * quality_multiplier, 2)
        
        # Generate summary
        summary = self._generate_summary(carbon_kg, water_liters, trees, energy_kwh)
        
        return CarbonMetrics(
            carbon_kg=carbon_kg,
            water_liters=water_liters,
            trees=trees,
            energy_kwh=energy_kwh,
            summary=summary
        )
    
    def get_price(self, material_type: str, weight_kg: float, quality_grade: int = 5) -> float:
        """Calculate price based on material type, weight, and quality"""
        base_price = self.prices.get(material_type, self.prices["mixed"])
        
        # Quality adjustment: -20% to +20% based on grade
        quality_adjustment = 1 + ((quality_grade - 5) * 0.04)
        
        return round(base_price * weight_kg * quality_adjustment, 2)
    
    def update_mandi_price(self, material_type: str, new_price: float):
        """Update the mandi price for a material type"""
        if material_type in self.prices:
            self.prices[material_type] = new_price
    
    def _generate_summary(self, carbon_kg: float, water_liters: float, trees: float, energy_kwh: float) -> str:
        """Generate a human-readable impact summary"""
        impacts = []
        
        if carbon_kg > 0:
            # Convert to relatable metrics
            if carbon_kg >= 1:
                km_not_driven = round(carbon_kg / 0.21, 1)  # Average car emits 0.21 kg CO2/km
                impacts.append(f"🚗 Saved {km_not_driven} km of driving emissions")
            impacts.append(f"🌍 {carbon_kg} kg CO₂ saved")
        
        if water_liters >= 100:
            # Convert to buckets (1 bucket = 20 liters)
            buckets = int(water_liters / 20)
            impacts.append(f"💧 Saved {buckets} buckets of water")
        elif water_liters > 0:
            impacts.append(f"💧 {water_liters} liters of water saved")
        
        if trees >= 0.01:
            if trees >= 1:
                impacts.append(f"🌳 Equivalent to saving {round(trees, 1)} trees")
            else:
                impacts.append(f"🌳 Contributed to saving trees")
        
        if energy_kwh >= 1:
            # Convert to phone charges (1 phone charge = ~0.01 kWh)
            phone_charges = int(energy_kwh / 0.01)
            if phone_charges >= 100:
                impacts.append(f"⚡ {phone_charges} phone charges worth of energy saved")
            else:
                impacts.append(f"⚡ {energy_kwh} kWh of energy saved")
        
        return " | ".join(impacts) if impacts else "Contributing to a greener planet!"
    
    def get_cumulative_impact(self, materials: list) -> CarbonMetrics:
        """Calculate total impact from multiple material entries"""
        total_carbon = 0
        total_water = 0
        total_trees = 0
        total_energy = 0
        
        for material in materials:
            impact = self.calculate_impact(
                material.get("type", "mixed"),
                material.get("weight", 0),
                material.get("quality", 5)
            )
            total_carbon += impact.carbon_kg
            total_water += impact.water_liters
            total_trees += impact.trees
            total_energy += impact.energy_kwh
        
        return CarbonMetrics(
            carbon_kg=round(total_carbon, 2),
            water_liters=round(total_water, 2),
            trees=round(total_trees, 3),
            energy_kwh=round(total_energy, 2),
            summary=self._generate_summary(total_carbon, total_water, total_trees, total_energy)
        )

# Singleton instance
carbon_engine = CarbonEngine()
