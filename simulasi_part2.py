import pygame
import sys
import math
import random
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# Inisialisasi
pygame.init()
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Smart Parking Simulator - Fuzzy Mamdani System")

# Warna dan font
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (200, 200, 200)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
font = pygame.font.SysFont('Arial', 16)
title_font = pygame.font.SysFont('Arial', 24, bold=True)

# Posisi untuk 3 lahan parkir
parking_a_pos = (150, 300)
parking_b_pos = (500, 300)
parking_c_pos = (850, 300)
car_pos = [WIDTH // 2, 100]
speed = 3
target_pos = None
moving = False
recommendation = ""
cycle_count = 0
detected_cars = {"A": 0, "B": 0, "C": 0}  # Mobil yang terdeteksi di setiap lahan

# Status awal untuk 3 lahan
slot_a = 25
slot_b = 40
slot_c = 30
jarak_a = 30
jarak_b = 60
jarak_c = 45

# Fuzzy Mamdani System Setup
def setup_fuzzy_system():
    # Input variables
    jarak = ctrl.Antecedent(np.arange(0, 101, 1), 'jarak')
    slot = ctrl.Antecedent(np.arange(0, 51, 1), 'slot')
    
    # Output variable
    rekomendasi = ctrl.Consequent(np.arange(0, 101, 1), 'rekomendasi')
    
    # Membership functions for distance
    jarak['dekat'] = fuzz.trimf(jarak.universe, [0, 0, 50])
    jarak['sedang'] = fuzz.trimf(jarak.universe, [30, 50, 70])
    jarak['jauh'] = fuzz.trimf(jarak.universe, [50, 100, 100])
    
    # Membership functions for slots
    slot['sedikit'] = fuzz.trimf(slot.universe, [0, 0, 20])
    slot['cukup'] = fuzz.trimf(slot.universe, [10, 25, 40])
    slot['banyak'] = fuzz.trimf(slot.universe, [30, 50, 50])
    
    # Membership functions for recommendation
    rekomendasi['buruk'] = fuzz.trimf(rekomendasi.universe, [0, 0, 50])
    rekomendasi['cukup'] = fuzz.trimf(rekomendasi.universe, [30, 50, 70])
    rekomendasi['baik'] = fuzz.trimf(rekomendasi.universe, [50, 100, 100])
    
    # Fuzzy rules
    rule1 = ctrl.Rule(jarak['dekat'] & slot['banyak'], rekomendasi['baik'])
    rule2 = ctrl.Rule(jarak['dekat'] & slot['cukup'], rekomendasi['baik'])
    rule3 = ctrl.Rule(jarak['dekat'] & slot['sedikit'], rekomendasi['cukup'])
    
    rule4 = ctrl.Rule(jarak['sedang'] & slot['banyak'], rekomendasi['baik'])
    rule5 = ctrl.Rule(jarak['sedang'] & slot['cukup'], rekomendasi['cukup'])
    rule6 = ctrl.Rule(jarak['sedang'] & slot['sedikit'], rekomendasi['buruk'])
    
    rule7 = ctrl.Rule(jarak['jauh'] & slot['banyak'], rekomendasi['cukup'])
    rule8 = ctrl.Rule(jarak['jauh'] & slot['cukup'], rekomendasi['buruk'])
    rule9 = ctrl.Rule(jarak['jauh'] & slot['sedikit'], rekomendasi['buruk'])
    
    # Control system
    rekomendasi_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, 
                                          rule6, rule7, rule8, rule9])
    return ctrl.ControlSystemSimulation(rekomendasi_ctrl)

fuzzy_system = setup_fuzzy_system()

def hitung_rekomendasi(jarak, slot):
    fuzzy_system.input['jarak'] = jarak
    fuzzy_system.input['slot'] = slot
    fuzzy_system.compute()
    return fuzzy_system.output['rekomendasi']

def randomize_slots():
    global slot_a, slot_b, slot_c, detected_cars
    slot_a = random.randint(0, 50)
    slot_b = random.randint(0, 50)
    slot_c = random.randint(0, 50)
    
    # Randomly detect cars in parking lots
    detected_cars = {
        "A": random.randint(0, min(10, 50 - slot_a)),
        "B": random.randint(0, min(10, 50 - slot_b)),
        "C": random.randint(0, min(10, 50 - slot_c))
    }
    print(f"Slot baru - A: {slot_a}, B: {slot_b}, C: {slot_c}")
    print(f"Mobil terdeteksi - A: {detected_cars['A']}, B: {detected_cars['B']}, C: {detected_cars['C']}")

def calculate_recommendation():
    global recommendation, target_pos, moving, cycle_count
    
    # Adjust available slots based on detected cars
    adjusted_slot_a = max(0, slot_a - detected_cars['A'])
    adjusted_slot_b = max(0, slot_b - detected_cars['B'])
    adjusted_slot_c = max(0, slot_c - detected_cars['C'])
    
    rekom_a = hitung_rekomendasi(jarak_a, adjusted_slot_a)
    rekom_b = hitung_rekomendasi(jarak_b, adjusted_slot_b)
    rekom_c = hitung_rekomendasi(jarak_c, adjusted_slot_c)

    # Create recommendations dictionary
    recommendations = {
        'A': {'score': rekom_a, 'pos': parking_a_pos, 'jarak': jarak_a, 
              'slot': slot_a, 'adjusted_slot': adjusted_slot_a, 'detected': detected_cars['A']},
        'B': {'score': rekom_b, 'pos': parking_b_pos, 'jarak': jarak_b, 
              'slot': slot_b, 'adjusted_slot': adjusted_slot_b, 'detected': detected_cars['B']},
        'C': {'score': rekom_c, 'pos': parking_c_pos, 'jarak': jarak_c, 
              'slot': slot_c, 'adjusted_slot': adjusted_c, 'detected': detected_cars['C']}
    };
    
    # Filter only available parking lots
    available = {k: v for k, v in recommendations.items() if v['adjusted_slot'] > 0}
    
    if not available:
        recommendation = "Tidak ada lahan parkir tersedia ❌"
        target_pos = None
    else:
        # Find the best recommendation
        best = max(available.items(), key=lambda x: x[1]['score'])
        best_name = best[0]
        best_data = best[1]
        
        # Create comparison text
        others = {k: v for k, v in available.items() if k != best_name}
        comparison = " > ".join([f"{v['score']:.1f}" for v in others.values()])
        
        recommendation = (f"✅ Rekomendasi: Lahan {best_name} (Skor: {best_data['score']:.1f} > {comparison}) | "
                         f"Slot tersedia: {best_data['adjusted_slot']}/{best_data['slot']} | "
                         f"Terdeteksi: {best_data['detected']} mobil")
        target_pos = best_data['pos']
    
    moving = True
    cycle_count += 1

def draw_parking_lots():
    def draw_lot(pos, color, slot, name, detected):
        pygame.draw.rect(screen, color, (pos[0]-50, pos[1]-50, 100, 100), 2)
        
        # Draw available slots
        for i in range(min(5, max(0, slot - detected))):
            pygame.draw.rect(screen, GREEN, (pos[0]-40 + i*15, pos[1]-30, 10, 10))
        
        # Draw detected cars (occupied slots)
        for i in range(min(5, detected)):
            pygame.draw.rect(screen, RED, (pos[0]-40 + i*15, pos[1]-15, 10, 10))
        
        text = font.render(f"Lahan {name}: {slot-detected}/{slot} slot", True, BLACK)
        screen.blit(text, (pos[0]-50, pos[1]+40))
        
        # Draw detected cars info
        if detected > 0:
            detect_text = font.render(f"Terdeteksi: {detected}", True, RED)
            screen.blit(detect_text, (pos[0]-50, pos[1]+60))
    
    # Draw all three parking lots
    draw_lot(parking_a_pos, 
             GREEN if target_pos == parking_a_pos else RED, 
             slot_a, "A", detected_cars['A'])
    
    draw_lot(parking_b_pos, 
             GREEN if target_pos == parking_b_pos else BLUE, 
             slot_b, "B", detected_cars['B'])
    
    draw_lot(parking_c_pos, 
             GREEN if target_pos == parking_c_pos else PURPLE, 
             slot_c, "C", detected_cars['C'])

def move_car():
    global car_pos, moving
    
    if moving and target_pos:
        dx = target_pos[0] - car_pos[0]
        dy = target_pos[1] - car_pos[1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance < speed:
            car_pos = list(target_pos)
            moving = False
            pygame.time.delay(1500)
            reset_simulation()
        else:
            dx, dy = dx/distance, dy/distance
            car_pos[0] += dx * speed
            car_pos[1] += dy * speed

def reset_simulation():
    global car_pos, moving
    car_pos = [WIDTH // 2, 100]
    moving = False
    pygame.time.delay(500)
    randomize_slots()
    calculate_recommendation()

def draw_info_panel():
    pygame.draw.rect(screen, YELLOW, (0, 0, WIDTH, 100))
    pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, 100), 2)
    
    # Rekomendasi
    rec_text = title_font.render(recommendation, True, BLACK)
    screen.blit(rec_text, (WIDTH//2 - rec_text.get_width()//2, 15))
    
    # Info jarak
    jarak_text = font.render(
        f"Jarak: A={jarak_a}m | B={jarak_b}m | C={jarak_c}m | Siklus: {cycle_count}", 
        True, BLACK)
    screen.blit(jarak_text, (WIDTH//2 - jarak_text.get_width()//2, 45))
    
    # Fuzzy system info
    fuzzy_text = font.render("Sistem Fuzzy Mamdani: Jarak (dekat, sedang, jauh) & Slot (sedikit, cukup, banyak)", 
                            True, BLACK)
    screen.blit(fuzzy_text, (WIDTH//2 - fuzzy_text.get_width()//2, 70))

def draw_car():
    pygame.draw.circle(screen, BLUE, (int(car_pos[0]), int(car_pos[1])), 10)
    pygame.draw.circle(screen, BLACK, (int(car_pos[0]), int(car_pos[1])), 10, 1)
    
    if moving and target_pos:
        light_x = car_pos[0] + 15 if target_pos[0] > car_pos[0] else car_pos[0] - 15
        pygame.draw.circle(screen, GREEN, (light_x, int(car_pos[1])), 5)

def main():
    calculate_recommendation()
    
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_simulation()
                elif event.key == pygame.K_SPACE:
                    global moving
                    moving = not moving
                elif event.key == pygame.K_f:  # Show fuzzy membership functions
                    show_fuzzy_graphs()
        
        screen.fill(WHITE)
        
        if moving:
            move_car()
        
        draw_parking_lots()
        draw_info_panel()
        draw_car()
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

def show_fuzzy_graphs():
    # Visualize the fuzzy membership functions
    import matplotlib.pyplot as plt
    
    # Setup new Antecedents/Consequents for visualization
    jarak = ctrl.Antecedent(np.arange(0, 101, 1), 'jarak')
    slot = ctrl.Antecedent(np.arange(0, 51, 1), 'slot')
    rekomendasi = ctrl.Consequent(np.arange(0, 101, 1), 'rekomendasi')
    
    # Membership functions
    jarak['dekat'] = fuzz.trimf(jarak.universe, [0, 0, 50])
    jarak['sedang'] = fuzz.trimf(jarak.universe, [30, 50, 70])
    jarak['jauh'] = fuzz.trimf(jarak.universe, [50, 100, 100])
    
    slot['sedikit'] = fuzz.trimf(slot.universe, [0, 0, 20])
    slot['cukup'] = fuzz.trimf(slot.universe, [10, 25, 40])
    slot['banyak'] = fuzz.trimf(slot.universe, [30, 50, 50])
    
    rekomendasi['buruk'] = fuzz.trimf(rekomendasi.universe, [0, 0, 50])
    rekomendasi['cukup'] = fuzz.trimf(rekomendasi.universe, [30, 50, 70])
    rekomendasi['baik'] = fuzz.trimf(rekomendasi.universe, [50, 100, 100])
    
    # Visualize
    fig, (ax0, ax1, ax2) = plt.subplots(nrows=3, figsize=(8, 9))
    
    jarak.view(ax=ax0)
    slot.view(ax=ax1)
    rekomendasi.view(ax=ax2)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()