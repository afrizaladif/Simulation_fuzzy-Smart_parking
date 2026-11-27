import pygame
import sys
import math
import random
from fuzzy_logic import hitung_rekomendasi

# Inisialisasi
pygame.init()
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Smart Parking Simulator - 3 Lahan")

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

# Status awal untuk 3 lahan
slot_a = 25
slot_b = 40
slot_c = 30
jarak_a = 30
jarak_b = 60
jarak_c = 45

# Variabel untuk animasi
cars_in = []
cars_out = []
auto_mode = True
delay_counter = 0
stats = {"masuk": 0, "keluar": 0}

def randomize_slots():
    global slot_a, slot_b, slot_c
    slot_a = random.randint(0, 50)
    slot_b = random.randint(0, 50)
    slot_c = random.randint(0, 50)

def calculate_recommendation():
    global recommendation, target_pos, moving, cycle_count
    
    rekom_a = hitung_rekomendasi(jarak_a, slot_a)
    rekom_b = hitung_rekomendasi(jarak_b, slot_b)
    rekom_c = hitung_rekomendasi(jarak_c, slot_c)

    recommendations = {
        'A': {'score': rekom_a, 'pos': parking_a_pos, 'jarak': jarak_a, 'slot': slot_a},
        'B': {'score': rekom_b, 'pos': parking_b_pos, 'jarak': jarak_b, 'slot': slot_b},
        'C': {'score': rekom_c, 'pos': parking_c_pos, 'jarak': jarak_c, 'slot': slot_c}
    }
    
    available = {k: v for k, v in recommendations.items() if v['slot'] > 0}
    
    if not available:
        recommendation = "Tidak ada lahan parkir tersedia ❌"
        target_pos = None
    else:
        best = max(available.items(), key=lambda x: x[1]['score'])
        best_name = best[0]
        best_score = best[1]['score']
        
        others = {k: v for k, v in available.items() if k != best_name}
        comparison = " > ".join([f"{v['score']:.1f}" for v in others.values()])
        
        recommendation = f"✅ Rekomendasi: Lahan {best_name} (Skor: {best_score:.1f} > {comparison})"
        target_pos = best[1]['pos']
    
    moving = True
    cycle_count += 1

def draw_parking_lots():
    def draw_lot(pos, color, slot, name):
        pygame.draw.rect(screen, color, (pos[0]-50, pos[1]-50, 100, 100), 2)
        
        # Indikator slot
        for i in range(min(5, max(0, slot))):
            slot_color = GREEN if slot > 10 else ORANGE if slot > 5 else RED
            pygame.draw.rect(screen, slot_color, (pos[0]-40 + i*15, pos[1]-30, 10, 10))
        
        # Status lahan
        status = "Hampir Penuh!" if slot < 5 else "Sedang" if slot < 15 else "Banyak"
        status_color = RED if slot < 5 else ORANGE if slot < 15 else GREEN
        status_text = font.render(status, True, status_color)
        screen.blit(status_text, (pos[0]-50, pos[1]+60))
        
        # Jumlah slot
        text = font.render(f"Lahan {name}: {slot}/50", True, BLACK)
        screen.blit(text, (pos[0]-50, pos[1]+40))
    
    draw_lot(parking_a_pos, RED, slot_a, "A")
    draw_lot(parking_b_pos, BLUE, slot_b, "B")
    draw_lot(parking_c_pos, PURPLE, slot_c, "C")

def move_car():
    global car_pos, moving
    
    if moving and target_pos:
        dx = target_pos[0] - car_pos[0]
        dy = target_pos[1] - car_pos[1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance < speed:
            car_pos = list(target_pos)
            moving = False
            process_parking()
        else:
            dx, dy = dx/distance, dy/distance
            car_pos[0] += dx * speed
            car_pos[1] += dy * speed

def process_parking():
    global slot_a, slot_b, slot_c, delay_counter
    
    # Tentukan jumlah mobil masuk/keluar secara acak (1-3)
    num = random.randint(1, 3)
    
    # 70% masuk, 30% keluar
    action = "masuk" if random.random() < 0.7 else "keluar"
    
    if target_pos == parking_a_pos:
        if action == "masuk" and slot_a >= num:
            slot_a -= num
            stats["masuk"] += num
            # Tambahkan animasi mobil masuk
            cars_in.append({"pos": list(car_pos), "count": num, "timer": 30})
        elif action == "keluar" and slot_a + num <= 50:
            slot_a += num
            stats["keluar"] += num
            # Tambahkan animasi mobil keluar
            for _ in range(num):
                cars_out.append({
                    "pos": list(car_pos),
                    "target": [random.randint(100, WIDTH-100), 0],
                    "speed": random.uniform(1.5, 3)
                })
    
    elif target_pos == parking_b_pos:
        if action == "masuk" and slot_b >= num:
            slot_b -= num
            stats["masuk"] += num
            cars_in.append({"pos": list(car_pos), "count": num, "timer": 30})
        elif action == "keluar" and slot_b + num <= 50:
            slot_b += num
            stats["keluar"] += num
            for _ in range(num):
                cars_out.append({
                    "pos": list(car_pos),
                    "target": [random.randint(100, WIDTH-100), 0],
                    "speed": random.uniform(1.5, 3)
                })
    
    elif target_pos == parking_c_pos:
        if action == "masuk" and slot_c >= num:
            slot_c -= num
            stats["masuk"] += num
            cars_in.append({"pos": list(car_pos), "count": num, "timer": 30})
        elif action == "keluar" and slot_c + num <= 50:
            slot_c += num
            stats["keluar"] += num
            for _ in range(num):
                cars_out.append({
                    "pos": list(car_pos),
                    "target": [random.randint(100, WIDTH-100), 0],
                    "speed": random.uniform(1.5, 3)
                })
    
    delay_counter = 60  # Delay sebelum reset

def reset_simulation():
    global car_pos, moving
    car_pos = [WIDTH // 2, 100]
    moving = False
    randomize_slots()
    calculate_recommendation()

def draw_info_panel():
    pygame.draw.rect(screen, YELLOW, (0, 0, WIDTH, 80))
    pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, 80), 2)
    
    rec_text = title_font.render(recommendation, True, BLACK)
    screen.blit(rec_text, (WIDTH//2 - rec_text.get_width()//2, 15))
    
    info_text = font.render(
        f"Jarak: A={jarak_a}m | B={jarak_b}m | C={jarak_c}m | Siklus: {cycle_count} | Mobil Masuk: {stats['masuk']} | Keluar: {stats['keluar']}", 
        True, BLACK)
    screen.blit(info_text, (WIDTH//2 - info_text.get_width()//2, 45))

def draw_car():
    pygame.draw.circle(screen, BLUE, (int(car_pos[0]), int(car_pos[1])), 10)
    pygame.draw.circle(screen, BLACK, (int(car_pos[0]), int(car_pos[1])), 10, 1)
    
    if moving and target_pos:
        light_x = car_pos[0] + 15 if target_pos[0] > car_pos[0] else car_pos[0] - 15
        pygame.draw.circle(screen, GREEN, (light_x, int(car_pos[1])), 5)

def update_animations():
    global delay_counter
    
    # Update mobil masuk
    for car in cars_in[:]:
        car["timer"] -= 1
        if car["timer"] <= 0:
            cars_in.remove(car)
    
    # Update mobil keluar
    for car in cars_out[:]:
        dx = car["target"][0] - car["pos"][0]
        dy = car["target"][1] - car["pos"][1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance < car["speed"]:
            cars_out.remove(car)
        else:
            dx, dy = dx/distance, dy/distance
            car["pos"][0] += dx * car["speed"]
            car["pos"][1] += dy * car["speed"]
    
    # Delay sebelum reset
    if not moving and delay_counter > 0:
        delay_counter -= 1
        if delay_counter == 0:
            reset_simulation()

def draw_animations():
    # Gambar mobil masuk
    for car in cars_in:
        pygame.draw.circle(screen, GREEN, (int(car["pos"][0]), int(car["pos"][1])), 8)
        pygame.draw.circle(screen, BLACK, (int(car["pos"][0]), int(car["pos"][1])), 8, 1)
        count_text = font.render(str(car["count"]), True, WHITE)
        screen.blit(count_text, (int(car["pos"][0])-5, int(car["pos"][1])-5))
    
    # Gambar mobil keluar
    for car in cars_out:
        pygame.draw.circle(screen, ORANGE, (int(car["pos"][0]), int(car["pos"][1])), 8)
        pygame.draw.circle(screen, BLACK, (int(car["pos"][0]), int(car["pos"][1])), 8, 1)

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
                    global auto_mode
                    auto_mode = not auto_mode
        
        screen.fill(WHITE)
        
        if auto_mode:
            move_car()
            update_animations()
        
        draw_parking_lots()
        draw_info_panel()
        draw_car()
        draw_animations()
        
        # Tampilkan mode
        mode_text = font.render(f"Mode: {'Otomatis' if auto_mode else 'Manual'} (SPACE untuk toggle)", True, BLACK)
        screen.blit(mode_text, (10, HEIGHT-20))
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()