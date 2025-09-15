import tkinter as tk
from tkinter import ttk
from datetime import datetime


class SortableTreeview(ttk.Treeview):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._sort_states = {}

    def sort_column(self, col, col_index):
        items = [(self.set(k, col), k) for k in self.get_children("")]
        reverse = self._sort_states.get(col, False)
        try:
            items.sort(key=lambda t: float(t[0]) if t[0] else 0, reverse=reverse)
        except ValueError:
            items.sort(key=lambda t: t[0], reverse=reverse)
        for index, (val, k) in enumerate(items):
            self.move(k, "", index)
        self._sort_states[col] = not reverse


class ObjectTable(ttk.Frame):
    """Таблица объектов во вкладке"""
    def __init__(self, master):
        super().__init__(master)
        self.object_rows = {}
        self.enter_times = {}

        style = ttk.Style(self)
        style.theme_use("clam")

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        self.tree = SortableTreeview(
            frame,
            columns=("object_id", "class", "enter_time", "exit_time", "duration"),
            show="headings"
        )
        self.tree.grid(row=0, column=0, sticky="nsew")

        vscroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vscroll.set)
        vscroll.grid(row=0, column=1, sticky="ns")

        headers = [
            ("object_id", "ID объекта", 120),
            ("class", "Класс", 150),
            ("enter_time", "Вход", 120),
            ("exit_time", "Выход", 120),
            ("duration", "Длительность (с)", 100),
        ]
        for i, (col, text, w) in enumerate(headers):
            self.tree.heading(col, text=text,
                              command=lambda c=col, idx=i: self.tree.sort_column(c, idx))
            self.tree.column(col, width=w, anchor="center")

        self.tree.tag_configure("oddrow", background="#f4f6f9")
        self.tree.tag_configure("evenrow", background="#ffffff")

    def process_event(self, data: dict):
        """Обновление таблицы по JSON событию"""
        try:
            obj_id = str(data["object_id"])
            cls_name = data["class"]
            event = data["event"].upper()
            ts = datetime.now().strftime("%H:%M:%S")
            dur_seconds = str(int(float(data.get("duration", 0) or 0)))

            if event.startswith("ENT"):
                if obj_id in self.object_rows:
                    item = self.object_rows[obj_id]
                    prev = list(self.tree.item(item, "values"))
                    prev[1] = cls_name
                    prev[2] = ts
                    self.tree.item(item, values=tuple(prev))
                else:
                    idx = len(self.tree.get_children())
                    tag = "evenrow" if idx % 2 == 0 else "oddrow"
                    item = self.tree.insert(
                        "", "end",
                        values=(obj_id, cls_name, ts, "", ""),
                        tags=(tag,)
                    )
                    self.object_rows[obj_id] = item
                    self.enter_times[obj_id] = datetime.now()

            elif event.startswith("EXI"):
                if obj_id in self.object_rows:
                    item = self.object_rows[obj_id]
                    enter_dt = self.enter_times.get(obj_id)
                    if enter_dt:
                        dur_seconds = str(int((datetime.now() - enter_dt).total_seconds()))
                        enter_str = enter_dt.strftime("%H:%M:%S")
                    else:
                        enter_str = ""
                    self.tree.item(
                        item,
                        values=(obj_id, cls_name, enter_str, ts, dur_seconds)
                    )
                else:
                    idx = len(self.tree.get_children())
                    tag = "evenrow" if idx % 2 == 0 else "oddrow"
                    self.tree.insert(
                        "", "end",
                        values=(obj_id, cls_name, "", ts, dur_seconds),
                        tags=(tag,)
                    )
        except Exception as e:
            print("Ошибка обработки события:", e)
