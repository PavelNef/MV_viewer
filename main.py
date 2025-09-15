import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import cv2
import threading
from gui import ObjectTable

VIDEO_STREAM = "rtsp://admin:123456@192.168.77.110:554/stream1"


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Береговое приложение")
        self.geometry("900x600")

        # --- Notebook ---
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        # --- Вкладка Камера ---
        self.frame_camera = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_camera, text="Камера")
        self.video_label = tk.Label(self.frame_camera, text="Нет сигнала", bg="black", fg="white", font=("Segoe UI", 14))
        self.video_label.pack(fill="both", expand=True)

        # --- Вкладка Таблица ---
        self.frame_table = ObjectTable(self.notebook)
        self.notebook.add(self.frame_table, text="Таблица")

        # --- Камера в отдельном потоке ---
        self.cap = cv2.VideoCapture(VIDEO_STREAM, cv2.CAP_FFMPEG)
        self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 3000)
        self.cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 3000)
        self.frame = None
        self.cam_available = self.cap.isOpened()

        threading.Thread(target=self.capture_loop, daemon=True).start()
        self.update_gui()

    def capture_loop(self):
        while True:
            if self.cam_available:
                ret, frame = self.cap.read()
                if ret:
                    self.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                else:
                    self.cam_available = False
            else:
                # ждем немного перед следующей попыткой
                cv2.waitKey(500)

    def update_gui(self):
        if self.frame is not None:
            img = Image.fromarray(self.frame)
            img = img.resize((900, 500))
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk, text="")
        else:
            self.video_label.configure(text="Нет сигнала", image="", bg="black", fg="white")
        self.after(100, self.update_gui)


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
