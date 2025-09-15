import socket
import json

HOST = "0.0.0.0"
PORT_EVENTS = 5001

def event_server(gui):
    """TCP сервер для приёма JSON событий"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, PORT_EVENTS))
    sock.listen(5)
    print(f"[Receiver] Слушаем события на {HOST}:{PORT_EVENTS}")

    while True:
        conn, addr = sock.accept()
        print("Подключился:", addr)
        with conn:
            buffer = ""
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                buffer += data.decode("utf-8")
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    try:
                        evt = json.loads(line.strip())
                        gui.master.after(0, gui.process_event, evt)
                    except Exception as e:
                        print("Ошибка парсинга JSON:", e)
