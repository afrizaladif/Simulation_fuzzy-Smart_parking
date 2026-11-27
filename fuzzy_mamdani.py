import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

def create_fuzzy_system():
    # Input variables
    jarak = ctrl.Antecedent(np.arange(0, 101, 1), 'jarak')
    slot = ctrl.Antecedent(np.arange(0, 51, 1), 'slot')
    
    # Output variable dengan fungsi keanggotaan (Mamdani)
    rekom = ctrl.Consequent(np.arange(0, 11, 1), 'rekom')

    # Membership functions
    jarak['dekat'] = fuzz.trimf(jarak.universe, [0, 0, 50])
    jarak['jauh'] = fuzz.trimf(jarak.universe, [50, 100, 100])

    slot['sedikit'] = fuzz.trimf(slot.universe, [0, 0, 20])
    slot['banyak'] = fuzz.trimf(slot.universe, [20, 50, 50])

    rekom['buruk'] = fuzz.trimf(rekom.universe, [0, 0, 5])
    rekom['baik'] = fuzz.trimf(rekom.universe, [5, 10, 10])

    # Rules
    rule1 = ctrl.Rule(jarak['dekat'] & slot['banyak'], rekom['baik'])
    rule2 = ctrl.Rule(jarak['jauh'] | slot['sedikit'], rekom['buruk'])

    return ctrl.ControlSystem([rule1, rule2])

def hitung_rekomendasi(jarak, slot):
    try:
        # Validasi input
        if not (0 <= jarak <= 100):
            raise ValueError(f"Nilai jarak {jarak} di luar batas (0-100)")
        if not (0 <= slot <= 50):
            raise ValueError(f"Nilai slot {slot} di luar batas (0-50)")

        # Buat sistem fuzzy
        system = create_fuzzy_system()
        
        # Buat simulasi
        sim = ctrl.ControlSystemSimulation(system)
        
        # Set input
        sim.input['jarak'] = jarak
        sim.input['slot'] = slot

        # Hitung
        sim.compute()

        return sim.output['rekom']

    except Exception as e:
        print(f"[ERROR] Gagal menghitung rekomendasi: {e}")
        return None

# Contoh penggunaan
if __name__ == "__main__":
    # Test dengan Mamdani
    print("Hasil (jarak=30, slot=30):", hitung_rekomendasi(30, 30))
    print("Hasil (jarak=70, slot=10):", hitung_rekomendasi(70, 10))
    print("Hasil (jarak=20, slot=40):", hitung_rekomendasi(20, 40))
    print("Hasil (jarak=80, slot=5):", hitung_rekomendasi(80, 5))