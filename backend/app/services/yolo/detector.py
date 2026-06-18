import cv2
import numpy as np
import base64
import time
import os
import torch
import sqlite3
import queue
import threading
from datetime import datetime
from pathlib import Path
from collections import defaultdict
from ultralytics import YOLO


DEVICE = "mps" if torch.backends.mps.is_available() else ("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"[DEVICE] Using device: {DEVICE}")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = BASE_DIR / "traffic.db"
WEIGHTS_PATH = BASE_DIR / "models" / "weight" / "best2.pt"


DEFAULT_LINE_Y = 220

FRAME_SKIP = 1   # Обрабатываем каждый кадр
FPS_LIMIT = 25   # Целевой FPS
CONF_THRESHOLD = 0.25


_model = None
track_history = defaultdict(list)
counted_ids = set()
car_counter = 0
last_saved_count = 0

frame_queue = queue.Queue(maxsize=2)  # Защита от переполнения памяти
worker_running = False
worker_thread = None
state_lock = threading.Lock()
last_frame_time = 0


def load_model():
    print(f"[YOLO] Загрузка модели: {WEIGHTS_PATH}")
    return YOLO(str(WEIGHTS_PATH))

def get_model():
    global _model
    if _model is None:
        _model = load_model()
    return _model

def open_video_source(source):
    if isinstance(source, str) and ("youtube.com" in source or "youtu.be" in source):
        import yt_dlp
        print(f"[YT-DLP] Запрос потока с YouTube: {source}")
        ydl_opts = {
            "quiet": True, 
            "format": "best[height<=720]/worst",
            "socket_timeout": 30,
            "retries": 3,
            "js_runtimes": {"deno": {}},
            "cookiefile": str(BASE_DIR / "youtube_cookies.txt"),
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(source, download=False)
                source = info["url"]
                print(f"[YT-DLP] URL получен успешно")
        except Exception as e:
            print(f"[YT-DLP ERROR] {e}")
            raise

    print(f"[OPENCV] Открываю источник: {source[:50]}...")
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "timeout;3000000" 
    cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    if not cap.isOpened():
        print("[OPENCV ERROR] Не удалось открыть источник!")
    else:
        print("[OPENCV] Источник открыт успешно!")
    
    return cap

def save_traffic_log(camera_id: int, cars_count: int):
    """Прямая безопасная запись логов в вашу базу данных PostgreSQL."""
    import psycopg2
    try:
        current_datetime = datetime.now()
        current_datetime_str = current_datetime.strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"[POSTGRES TRY] Попытка записи. Время: {current_datetime_str}, Машин: {cars_count}")

        conn = psycopg2.connect(
            dbname="human_monitor_db",
            user="sardor",
            password="",
            host="localhost",
            port="5433"
        )
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO traffic_logs (camera_id, timestamp, cars_count)
            VALUES (%s, %s, %s)
        """, (camera_id, current_datetime, cars_count))

        conn.commit()
        cur.close()
        conn.close()
        print(f"[POSTGRES SUCCESS] Лог успешно сохранен в PostgreSQL! Камера: {camera_id}")

    except Exception as e:
        print("[POSTGRES ERROR] Ошибка записи в базу данных PostgreSQL:", e)

def frame_to_base64(frame, quality=70):
    _, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    return base64.b64encode(buffer).decode("utf-8")

def crossed(prev_y, curr_y, line_y):
    # Двунаправленный подсчет (сверху-вниз и снизу-вверх)
    return (prev_y < line_y and curr_y >= line_y) or (prev_y > line_y and curr_y <= line_y)

# =========================================================
# CORE COMPUTER VISION ENGINE
# =========================================================

def detect_objects(frame, camera_id=1, conf_threshold=0.15, line_y=None, frame_id=0):
    global car_counter

    if line_y is None:
        line_y = DEFAULT_LINE_Y

    model = get_model()
    results = model.track(
        source=frame, persist=True, conf=conf_threshold,
        imgsz=480, device=DEVICE, verbose=False
    )[0]

    annotated = frame.copy()
    detections = []
    
    height, width, _ = frame.shape
    cv2.line(annotated, (0, line_y), (width, line_y), (255, 255, 0), 3)

    if results.boxes is None or len(results.boxes) == 0:
        cv2.putText(annotated, f"Total Vehicles Crossed: {car_counter}", (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        return annotated, detections, 0

    boxes_count = len(results.boxes)
    if frame_id > 0 and frame_id % 30 == 0:
        class_set = set()
        for b in results.boxes:
            if b.cls is not None and len(b.cls) > 0:
                class_set.add(model.names[int(b.cls[0])])
        print(f"[DETECT] Frame #{frame_id}: {boxes_count} boxes, classes={class_set}")

    for box in results.boxes:
        if box.id is None:
            continue

        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        class_name = model.names[cls_id]

        if class_name != "vehicle":
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        track_id = int(box.id[0])

        bbox_area = (x2 - x1) * (y2 - y1)
        if bbox_area < 2000:
            continue

        with state_lock:
            track_history[track_id].append((cx, cy))
            if len(track_history[track_id]) > 2:
                track_history[track_id].pop(0)

            if len(track_history[track_id]) == 2:
                prev = track_history[track_id][0]
                curr = track_history[track_id][1]

                if track_id not in counted_ids:
                    if crossed(prev[1], curr[1], line_y):
                        car_counter += 1
                        counted_ids.add(track_id)
                        
                        # ТРИГГЕР СОБЫТИЯ: Записываем в PostgreSQL строго в момент пересечения!
                        save_traffic_log(camera_id, 1) 

        # Отрисовка UI
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 200, 255), 2)
        cv2.circle(annotated, (cx, cy), 4, (0, 0, 255), -1)
        cv2.putText(annotated, f"ID: {track_id}", (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)

        detections.append({
            "id": track_id, "class": class_name, "confidence": round(conf, 3),
            "bbox": [x1, y1, x2, y2], "category": "vehicle"
        })

    cv2.putText(annotated, f"Total Vehicles Crossed: {car_counter}", (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return annotated, detections, len(results.boxes)


# =========================================================
# ИСПРАВЛЕННЫЙ ВОРКЕР (Очищен от багов со счетчиком)
# =========================================================

def _video_processing_worker(source, camera_id, conf_threshold, line_y=None):
    global worker_running, last_frame_time
    print("[THREAD-WORKER] Фоновый движок успешно запущен.")
    print(f"[THREAD-WORKER] Source: {source}")
    
    while worker_running:
        cap = None
        try:
            print("[THREAD-WORKER] Открываю видео источник...")
            cap = open_video_source(source)
            
            if not cap.isOpened():
                print("[THREAD-WORKER ERROR] Не удалось открыть источник!")
                time.sleep(3)
                continue
                
            print("[THREAD-WORKER] Источник открыт успешно!")
            frame_id = 0
            
            while worker_running:
                ret, frame = cap.read()
                if not ret:
                    print("[THREAD-WORKER] Сбой чтения фрейма. Переподключение...")
                    break

                frame_id += 1
                if frame_id % FRAME_SKIP != 0:
                    continue

                if frame_id % 30 == 0:
                    print(f"[THREAD-WORKER] Обработан кадр #{frame_id}")

                frame_start = time.time()

                # Передаем camera_id и line_y внутрь детектора
                annotated, detections, vehicle_count = detect_objects(frame, camera_id, conf_threshold, line_y, frame_id)

                packet = {
                    "frame_b64": frame_to_base64(annotated),
                    "car_count": car_counter,
                    "detections": detections,
                    "current_frame_vehicles": vehicle_count,
                    "fps": FPS_LIMIT
                }
                
                last_frame_time = time.time()

                if frame_queue.full():
                    try:
                        frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                        
                frame_queue.put(packet)

                elapsed = time.time() - frame_start
                sleep_time = (1.0 / FPS_LIMIT) - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
                
        except Exception as e:
            print(f"[THREAD-WORKER ERROR]: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(3)
        finally:
            if cap:
                cap.release()
                
    worker_running = False
    print("[THREAD-WORKER] Фоновый движок полностью остановлен.")


# =========================================================
# БЕЗОПАСНЫЙ СИНГЛТОН-ИНТЕРФЕЙС СТРИМА (stream_frames)
# =========================================================

def stream_frames(source, camera_id=1, conf_threshold=None, line_y=None):
    global worker_running, worker_thread, last_frame_time
    if conf_threshold is None:
        conf_threshold = CONF_THRESHOLD

    # Проверяем нужно ли перезапустить поток
    need_restart = False
    
    if worker_thread is not None and not worker_thread.is_alive():
        print("[STREAM] Предыдущий поток умер. Перезапуск...")
        worker_running = False
        need_restart = True
    
    if not worker_running or need_restart:
        # Очищаем старую очередь
        while not frame_queue.empty():
            try:
                frame_queue.get_nowait()
            except queue.Empty:
                break

        worker_running = True
        last_frame_time = time.time()
        worker_thread = threading.Thread(
            target=_video_processing_worker,
            args=(source, camera_id, conf_threshold, line_y),
            daemon=True
        )
        worker_thread.start()
        print(f"[STREAM] Запущен новый поток обработки. Line Y: {line_y}")
    else:
        print("[STREAM] Подключение к уже запущенному фоновому потоку.")

    try:
        while worker_running:
            try:
                packet = frame_queue.get(timeout=5)
                yield packet
            except queue.Empty:
                # Проверяем жив ли поток
                if worker_thread and not worker_thread.is_alive():
                    print("[STREAM] Поток умер во время работы. Выход.")
                    worker_running = False
                    break
                continue
    finally:
        pass