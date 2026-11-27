import pygame
import sys
import math
import random
from fuzzy_mamdani import hitung_rekomendasi  # Make sure this uses Mamdani method

# Inisialisasi
pygame.init()
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Smart Parking Simulator - Mamdani Fuzzy System")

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
parking_lots = {
    'A': {'pos': (150, 300), 'jarak': 30, 'slot': 25, 'color': RED},
    'B': {'pos': (500, 300), 'jarak': 60, 'slot': 40, 'color': BLUE},
    'C': {'pos': (850, 300), 'jarak': 45, 'slot': 30, 'color': PURPLE}
}

car_pos = [WIDTH // 2, 100]
speed = 3
target_pos = None
moving = False
recommendation = ""
cycle_count = 0

# Variabel untuk animasi
cars_in = []
cars_out = []
auto_mode = True
delay_counter = 0
stats = {"masuk": 0, "keluar": 0}

def randomize_slots():
    for lot in parking_lots.values():
        lot['slot'] = random.randint(0, 50)

def calculate_recommendation():
    global recommendation, target_pos, moving, cycle_count
    
    recommendations = {}
    for name, lot in parking_lots.items():
        # Hitung rekomendasi menggunakan Mamdani fuzzy system
        score = hitung_rekomendasi(lot['jarak'], lot['slot'])
        recommendations[name] = {
            'score': score,
            'pos': lot['pos'],
            'jarak': lot['jarak'],
            'slot': lot['slot'],
            'color': lot['color']
        }
    
    # Filter hanya lahan yang memiliki slot tersedia
    available = {k: v for k, v in recommendations.items() if v['slot'] > 0}
    
    if not available:
        recommendation = "Tidak ada lahan parkir tersedia ❌"
        target_pos = None
    else:
        # Pilih lahan dengan skor tertinggi
        best = max(available.items(), key=lambda x: x[1]['score'])
        best_name = best[0]
        best_data = best[1]
        
        # Buat string perbandingan
        others = {k: v for k, v in available.items() if k != best_name}
        comparison = " > ".join([f"{k}={v['score']:.1f}" for k, v in others.items()])
        
        recommendation = f"✅ Rekomendasi: Lahan {best_name} (Skor: {best_data['score']:.1f}) > {comparison}"
        target_pos = best_data['pos']
    
    moving = True
    cycle_count += 1

def draw_parking_lots():
    for name, lot in parking_lots.items():
        pos = lot['pos']
        color = lot['color']
        slot = lot['slot']
        
        # Gambar kotak parkir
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
        
        # Info lahan
        info_text = font.render(f"Lahan {name}: {slot}/50", True, BLACK)
        screen.blit(info_text, (pos[0]-50, pos[1]+40))
        
        # Info fuzzy
        fuzzy_text = font.render(f"Jarak: {lot['jarak']}m | Skor: {hitung_rekomendasi(lot['jarak'], slot):.1f}", True, BLACK)
        screen.blit(fuzzy_text, (pos[0]-50, pos[1]+80))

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
    global delay_counter
    
    # Cari lahan yang dituju
    target_lot = None
    for name, lot in parking_lots.items():
        if tuple(lot['pos']) == target_pos:
            target_lot = name
            break
    
    if target_lot:
        # Tentukan jumlah mobil (1-3)
        num = random.randint(1, 3)
        action = "masuk" if random.random() < 0.7 else "keluar"
        
        if action == "masuk" and parking_lots[target_lot]['slot'] >= num:
            parking_lots[target_lot]['slot'] -= num
            stats["masuk"] += num
            cars_in.append({"pos": list(car_pos), "count": num, "timer": 30})
        elif action == "keluar" and parking_lots[target_lot]['slot'] + num <= 50:
            parking_lots[target_lot]['slot'] += num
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
    
    # Judul
    title = title_font.render("Sistem Parkir Cerdas dengan Logika Fuzzy Mamdani", True, BLACK)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 10))
    
    # Rekomendasi
    rec_text = font.render(recommendation, True, BLACK)
    screen.blit(rec_text, (WIDTH//2 - rec_text.get_width()//2, 40))
    
    # Statistik
    stats_text = font.render(
        f"Siklus: {cycle_count} | Mobil Masuk: {stats['masuk']} | Keluar: {stats['keluar']}", 
        True, BLACK)
    screen.blit(stats_text, (WIDTH//2 - stats_text.get_width()//2, 60))

def draw_car():
    pygame.draw.rect(screen, BLUE, (int(car_pos[0])-15, int(car_pos[1])-10, 30, 20))
    pygame.draw.rect(screen, BLACK, (int(car_pos[0])-15, int(car_pos[1])-10, 30, 20), 2)
    
    if moving and target_pos:
        # Lampu sein
        light_x = car_pos[0] + 20 if target_pos[0] > car_pos[0] else car_pos[0] - 20
        pygame.draw.circle(screen, GREEN, (int(light_x), int(car_pos[1])), 5)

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
        pygame.draw.rect(screen, GREEN, (int(car["pos"][0])-10, int(car["pos"][1])-8, 20, 16))
        pygame.draw.rect(screen, BLACK, (int(car["pos"][0])-10, int(car["pos"][1])-8, 20, 16), 1)
        count_text = font.render(str(car["count"]), True, WHITE)
        screen.blit(count_text, (int(car["pos"][0])-5, int(car["pos"][1])-5))
    
    # Gambar mobil keluar
    for car in cars_out:
        pygame.draw.rect(screen, ORANGE, (int(car["pos"][0])-10, int(car["pos"][1])-8, 20, 16))
        pygame.draw.rect(screen, BLACK, (int(car["pos"][0])-10, int(car["pos"][1])-8, 20, 16), 1)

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
                elif event.key == pygame.K_m:  # Manual recommendation
                    if not auto_mode and not moving:
                        calculate_recommendation()
        
        screen.fill(WHITE)
        
        if auto_mode:
            move_car()
            update_animations()
        
        draw_parking_lots()
        draw_info_panel()
        draw_car()
        draw_animations()
        
        # Tampilkan mode dan instruksi
        mode_text = font.render(
            f"Mode: {'Otomatis' if auto_mode else 'Manual'} " +
            "(SPACE: toggle, R: reset, M: manual rekomendasi)", 
            True, BLACK)
        screen.blit(mode_text, (10, HEIGHT-20))
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()