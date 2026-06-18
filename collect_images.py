import cv2
import os
import time
import subprocess
import json

VIDEO_URL = "https://www.youtube.com/live/sTF-6_xinUU?si=CIrmjH7e5zbeUh3Y"
OUTPUT_DIR = "dataset/images"
TOTAL_IMAGES = 300
FRAME_INTERVAL = 30
COOKIE_FILE = "backend/youtube_cookies.txt"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"[YT-DLP] Получение URL потока...")
result = subprocess.run(
    ["arch", "-arm64", "yt-dlp", "--cookies", COOKIE_FILE, "--remote-components", "ejs:github", 
     "-f", "best[height<=720]", "--dump-json", VIDEO_URL],
    capture_output=True, text=True, cwd="/Users/sardor/Desktop/BIfinal/human_monitor_bi"
)

if result.returncode != 0:
    print(f"[YT-DLP ERROR] {result.stderr}")
    exit(1)

info = json.loads(result.stdout)
stream_url = info["url"]
print(f"[YT-DLP] URL получен: {info.get('resolution', 'unknown')}")

print(f"[OPENCV] Подключение к потоку...")
cap = cv2.VideoCapture(stream_url)

if not cap.isOpened():
    print("[ERROR] Не удалось подключиться к потоку!")
    exit(1)

frame_count = 0
saved_count = 0

print(f"[START] Сохранение {TOTAL_IMAGES} изображений...")

while saved_count < TOTAL_IMAGES:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Поток оборвался. Переподключение...")
        cap.release()
        time.sleep(5)
        
        result = subprocess.run(
            ["arch", "-arm64", "yt-dlp", "--cookies", COOKIE_FILE, "--remote-components", "ejs:github", 
             "-f", "best[height<=720]", "--dump-json", VIDEO_URL],
            capture_output=True, text=True, cwd="/Users/sardor/Desktop/BIfinal/human_monitor_bi"
        )
        
        if result.returncode != 0:
            print("[FATAL] Не удалось получить новый URL.")
            break
            
        info = json.loads(result.stdout)
        stream_url = info["url"]
        cap = cv2.VideoCapture(stream_url)
        if not cap.isOpened():
            print("[FATAL] Не удалось переподключиться.")
            break
        continue

    frame_count += 1

    if frame_count % FRAME_INTERVAL == 0:
        filename = f"{OUTPUT_DIR}/image_{saved_count:04d}.jpg"
        cv2.imwrite(filename, frame)
        saved_count += 1
        print(f"[SAVED] {saved_count}/{TOTAL_IMAGES} -> {filename}")
        time.sleep(2)

cap.release()
print(f"[DONE] Собрано {saved_count} изображений в {OUTPUT_DIR}")
