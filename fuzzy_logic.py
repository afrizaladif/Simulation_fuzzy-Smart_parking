import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

def create_fuzzy_system():
    # Input variables
    jarak = ctrl.Antecedent(np.arange(0, 101, 1), 'jarak')
    slot = ctrl.Antecedent(np.arange(0, 51, 1), 'slot')
    
    # Output variable for Sugeno system
    rekom = ctrl.Consequent(np.arange(0, 11, 1), 'rekom', defuzzify_method='centroid')

    # Membership functions for inputs
    jarak['dekat'] = fuzz.trimf(jarak.universe, [0, 0, 50])
    jarak['sedang'] = fuzz.trimf(jarak.universe, [30, 50, 70])
    jarak['jauh'] = fuzz.trimf(jarak.universe, [50, 100, 100])

    slot['sedikit'] = fuzz.trimf(slot.universe, [0, 0, 20])
    slot['cukup'] = fuzz.trimf(slot.universe, [10, 20, 30])
    slot['banyak'] = fuzz.trimf(slot.universe, [20, 50, 50])

    # For Sugeno, we define output as constants, not membership functions
    rekom['buruk'] = 3.0
    rekom['cukup'] = 5.0
    rekom['baik'] = 8.0

    # Rules
    rules = [
        ctrl.Rule(jarak['dekat'] & slot['banyak'], rekom['baik']),
        ctrl.Rule(jarak['dekat'] & slot['cukup'], rekom['baik']),
        ctrl.Rule(jarak['dekat'] & slot['sedikit'], rekom['cukup']),
        ctrl.Rule(jarak['sedang'] & slot['banyak'], rekom['baik']),
        ctrl.Rule(jarak['sedang'] & slot['cukup'], rekom['cukup']),
        ctrl.Rule(jarak['sedang'] & slot['sedikit'], rekom['buruk']),
        ctrl.Rule(jarak['jauh'] & slot['banyak'], rekom['cukup']),
        ctrl.Rule(jarak['jauh'] & slot['cukup'], rekom['buruk']),
        ctrl.Rule(jarak['jauh'] & slot['sedikit'], rekom['buruk']),
        ctrl.Rule(jarak['dekat'] | slot['banyak'], rekom['baik']),
        ctrl.Rule(jarak['jauh'] | slot['sedikit'], rekom['buruk'])
    ]

    return ctrl.ControlSystem(rules)

def hitung_rekomendasi(jarak, slot):
    try:
        # Input validation
        if not (0 <= jarak <= 100):
            raise ValueError(f"Jarak {jarak} di luar range (0-100)")
        if not (0 <= slot <= 50):
            raise ValueError(f"Slot {slot} di luar range (0-50)")

        # Create fuzzy system
        system = create_fuzzy_system()
        
        # Create simulation
        sim = ctrl.ControlSystemSimulation(system)
        
        # Set inputs
        sim.input['jarak'] = jarak
        sim.input['slot'] = slot

        # Compute
        sim.compute()

        return sim.output['rekom']

    except Exception as e:
        print(f"[ERROR] Fuzzy system error: {str(e)}")
        return 0  # Return default value if computation fails

if __name__ == "__main__":
    # Test cases
    test_cases = [
        (30, 40), (70, 15), (20, 25),
        (80, 5), (50, 30), (10, 45), (60, 20)
    ]
    
    print("Hasil Tes Sistem Fuzzy Sugeno:")
    for jarak, slot in test_cases:
        hasil = hitung_rekomendasi(jarak, slot)
        print(f"Jarak: {jarak}m, Slot: {slot} => Skor: {hasil:.2f}")