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
