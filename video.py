import cv2

VIDEO_STREAM = "rtsp://192.168.77.110:8554/live"

def video_loop():
    """Вывод видеопотока с катера"""
    cap = cv2.VideoCapture(VIDEO_STREAM)
    if not cap.isOpened():
        print("Не удалось открыть видеопоток:", VIDEO_STREAM)
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        cv2.imshow("Катер - видео", frame)
        if cv2.waitKey(1) & 0xFF == ord(" "):
            break
    cap.release()
    cv2.destroyAllWindows()
