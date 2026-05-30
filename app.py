from flask import Flask, render_template, jsonify, request
import os
import random
import datetime

app = Flask(__name__)

# Ambil konfigurasi dari environment variables (ConfigMap)
APP_TITLE = os.environ.get("APP_TITLE", "Air Quality Monitor")
APP_SUBTITLE = os.environ.get("APP_SUBTITLE", "Pemantauan kualitas udara real-time - SDG 11")
DEFAULT_CITY = os.environ.get("DEFAULT_CITY", "jakarta")
REFRESH_INTERVAL = os.environ.get("REFRESH_INTERVAL", "5000")

# Data kota Indonesia
CITIES = {
    "jakarta": {"name": "Jakarta", "lat": -6.2088, "lon": 106.8456},
    "bandung": {"name": "Bandung", "lat": -6.9175, "lon": 107.6191},
    "surabaya": {"name": "Surabaya", "lat": -7.2575, "lon": 112.7521},
    "medan": {"name": "Medan", "lat": 3.5952, "lon": 98.6722},
    "denpasar": {"name": "Denpasar", "lat": -8.6705, "lon": 115.2126},
    "semarang": {"name": "Semarang", "lat": -6.9932, "lon": 110.4203},
    "yogyakarta": {"name": "Yogyakarta", "lat": -7.7956, "lon": 110.3695},
    "palembang": {"name": "Palembang", "lat": -2.9761, "lon": 104.7754},
}

def generate_aqi(city):
    """Generate simulasi data AQI per kota"""
    base = {
        "jakarta": 85, "bandung": 55, "surabaya": 75,
        "medan": 65, "denpasar": 40, "semarang": 60,
        "yogyakarta": 50, "palembang": 90
    }
    base_val = base.get(city, 60)
    aqi = max(10, min(200, base_val + random.randint(-15, 15)))
    return aqi

def get_aqi_category(aqi):
    if aqi <= 50:
        return {"label": "Baik", "color": "#22c55e", "desc": "Kualitas udara baik. Nikmati aktivitas luar ruangan."}
    elif aqi <= 100:
        return {"label": "Sedang", "color": "#eab308", "desc": "Kualitas udara dapat diterima. Pertimbangkan untuk mengurangi aktivitas berat."}
    elif aqi <= 150:
        return {"label": "Tidak Sehat (Sensitif)", "color": "#f97316", "desc": "Kelompok sensitif mungkin terpengaruh. Batasi aktivitas luar ruangan."}
    elif aqi <= 200:
        return {"label": "Tidak Sehat", "color": "#ef4444", "desc": "Semua orang mungkin mengalami efek kesehatan. Kurangi aktivitas di luar."}
    else:
        return {"label": "Sangat Tidak Sehat", "color": "#7c3aed", "desc": "Peringatan kesehatan darurat. Hindari aktivitas luar ruangan."}

@app.route("/")
def index():
    city = request.args.get("city", DEFAULT_CITY).lower()
    if city not in CITIES:
        city = DEFAULT_CITY
    return render_template("index.html",
        title=APP_TITLE,
        subtitle=APP_SUBTITLE,
        cities=CITIES,
        selected_city=city,
        refresh_interval=REFRESH_INTERVAL
    )

@app.route("/api/data")
def api_data():
    city = request.args.get("city", DEFAULT_CITY).lower()
    if city not in CITIES:
        city = DEFAULT_CITY

    aqi = generate_aqi(city)
    category = get_aqi_category(aqi)
    pm25 = round(aqi * 0.45 + random.uniform(-2, 2), 1)
    pm10 = round(aqi * 0.8 + random.uniform(-5, 5), 1)
    co = round(random.uniform(0.5, 4.5), 2)
    no2 = round(random.uniform(10, 80), 1)

    # History 24 jam simulasi
    now = datetime.datetime.now()
    history = []
    for i in range(24, 0, -1):
        t = now - datetime.timedelta(hours=i)
        h_aqi = max(10, min(200, aqi + random.randint(-20, 20)))
        history.append({
            "time": t.strftime("%H:%M"),
            "aqi": h_aqi
        })

    return jsonify({
        "city": CITIES[city]["name"],
        "aqi": aqi,
        "category": category,
        "pm25": pm25,
        "pm10": pm10,
        "co": co,
        "no2": no2,
        "history": history,
        "timestamp": now.strftime("%d %b %Y %H:%M:%S")
    })

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
