"""A Sorozatkezelőbe illesztett, Studio-stílusú képösszefűző panel."""
import os
import queue
import subprocess
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import studio_joiner as engine


class JoinerPanel:
    def __init__(self, host, parent, colors):
        self.host = host
        self.root = host.root
        self.colors = colors
        self.page = host._make_scrollable_page(parent)
        self.busy = False
        self.stop_event = threading.Event()
        self.events = queue.Queue()
        self.last_summary = None
        self.output_dir = None
        self.controls = []
        self.vars = {}
        for name, value in engine.DEFAULT_SETTINGS.items():
            cls = tk.StringVar if name == "max_height" else tk.BooleanVar if isinstance(value, bool) else tk.IntVar if isinstance(value, int) else tk.StringVar
            self.vars[name] = cls(master=self.root, value=value)
        self.last_valid_height = engine.DEFAULT_MAX_HEIGHT
        self.status = tk.StringVar(master=self.root, value="Készen áll.")
        self.output_hint = tk.StringVar(master=self.root)
        self.counts = [tk.StringVar(master=self.root, value="0") for _ in range(4)]
        self._build()
        self.vars["mode"].trace_add("write", lambda *_: self._update_controls())
        for name in ("folder", "destination"):
            self.vars[name].trace_add("write", lambda *_: self._update_output_hint())
        self._update_controls()
        self._update_output_hint()

    def _label(self, parent, text=None, **kwargs):
        c = self.colors
        return tk.Label(parent, text=text, bg=kwargs.pop("bg", c["mantle"]),
                        fg=kwargs.pop("fg", c["text"]), font=kwargs.pop("font", ("Segoe UI", 10)),
                        anchor=kwargs.pop("anchor", "w"), **kwargs)

    def _hint(self, parent, text=None, **kwargs):
        label = self._label(parent, text, fg=self.colors["overlay1"], font=("Segoe UI", 9),
                            justify="left", **kwargs)
        label.pack(fill="x", pady=(4, 0))
        label.bind("<Configure>", lambda e: label.configure(wraplength=max(100, e.width-4)))
        return label

    def _button(self, parent, text, command, style="Secondary.TButton", **kwargs):
        widget = ttk.Button(parent, text=text, command=command, style=style, **kwargs)
        return widget

    def _build(self):
        c = self.colors
        modes = self.host._card(self.page, "Összeillesztési mód")
        self.scales = {}
        self.mode_rows = {}
        self._hint(modes, "A képek számsorrendben, függőlegesen, az oldalarány megőrzésével egyesülnek. Kimenet: PNG.")
        specs = [
            ("max", "Max. kimeneti fájlok", "A képek magassága szerint egyenletesebben osztja el a fejezetet. Ha a magassághatár szükségessé teszi, több kimeneti kép készül.", "max_outputs", 50),
            ("fixed", "Képenkénti összeillesztés", "A megadott számú egymást követő kép kerül egy kimeneti képbe.", "per_group", 20),
            ("ashura", "Ashura (2-es)", "Képpáronként: 01 + 02, 03 + 04, …", None, None),
            ("four", "4-es összeillesztés", "Vortex / Elftoon / Thunderscan – négy kép csoportonként.", None, None),
        ]
        for mode, title, description, key, limit in specs:
            row = tk.Frame(modes, bg=c["mantle"], highlightthickness=1,
                           highlightbackground=c["border"])
            row.pack(fill="x", pady=(5, 0))
            row.grid_columnconfigure(1, weight=1)
            mark = tk.Frame(row, bg=c["mantle"], width=4)
            mark.grid(row=0, column=0, sticky="ns")
            left = tk.Frame(row, bg=c["mantle"])
            left.grid(row=0, column=1, sticky="nsew", padx=(8, 6), pady=6)
            heading = tk.Frame(left, bg=c["mantle"])
            heading.pack(fill="x")
            radio = tk.Radiobutton(heading, text=title, variable=self.vars["mode"], value=mode,
                                    bg=c["mantle"], fg=c["text"], selectcolor=c["surface0"],
                                    activebackground=c["mantle"], activeforeground=c["text"],
                                    disabledforeground=c["subtext0"], highlightthickness=1,
                                    highlightbackground=c["mantle"], highlightcolor=c["lavender"],
                                    anchor="w", font=("Segoe UI", 10), padx=0, pady=0)
            radio.pack(side="left")
            self.controls.append(radio)
            selected = self._label(heading, "", fg=c["lavender"], font=("Segoe UI", 9, "bold"))
            selected.pack(side="left", padx=(10, 0))
            hint = self._label(left, description, fg=c["overlay1"], font=("Segoe UI", 9),
                               justify="left")
            hint.pack(fill="x", padx=(21, 3), pady=(2, 0))
            hint.bind("<Configure>", lambda e, w=hint: w.configure(wraplength=max(100, e.width-2)))
            right = tk.Frame(row, bg=c["mantle"])
            right.grid(row=0, column=2, sticky="e", padx=(8, 10), pady=5)
            colored = [row, left, heading, right, hint, selected]
            if key:
                if mode == "max":
                    caption = self._label(right, "Cél darabszám", font=("Segoe UI", 9), fg=c["subtext0"])
                    caption.pack(anchor="e")
                    colored.append(caption)
                slider = tk.Scale(right, from_=1, to=limit, resolution=1, variable=self.vars[key],
                                  orient="horizontal", length=180, showvalue=True,
                                  sliderlength=18, width=12, borderwidth=0, highlightthickness=0,
                                  bg=c["mantle"], fg=c["text"], troughcolor=c["surface1"],
                                  activebackground=c["primary_hover"], font=("Segoe UI", 9))
                slider.pack(anchor="e")
                self.scales[mode] = slider
                if mode == "max":
                    hrow = tk.Frame(right, bg=c["mantle"])
                    hrow.pack(anchor="e", pady=(5, 0))
                    label = self._label(hrow, "Max. magasság", font=("Segoe UI", 9), fg=c["subtext0"])
                    label.pack(side="left", padx=(0, 6))
                    validate = (self.root.register(lambda v: not v or (v.isascii() and v.isdigit() and len(v) <= 7)), "%P")
                    self.height_entry = ttk.Entry(hrow, textvariable=self.vars["max_height"],
                                                  width=8, justify="right", validate="key",
                                                  validatecommand=validate)
                    self.height_entry.pack(side="left")
                    units = self._label(hrow, "px", font=("Segoe UI", 9), fg=c["subtext0"])
                    units.pack(side="left", padx=(5, 0))
                    colored.extend([hrow, label, units])
            else:
                badge = self._label(right, "2 kép / csoport" if mode == "ashura" else "4 kép / csoport",
                                    bg=c["surface0"], fg=c["lavender"], font=("Segoe UI", 9, "bold"),
                                    padx=12, pady=6)
                badge.pack(anchor="e")
                badge.bind("<Button-1>", lambda e, m=mode: self._select_mode(m))
            for widget in (row, mark, left, heading, hint, selected, right):
                widget.bind("<Button-1>", lambda e, m=mode: self._select_mode(m))
            self.mode_rows[mode] = (row, mark, radio, selected, hint, colored)

        paths = self.host._card(self.page, "Mappák")
        row = self.host._row(paths, "Forrásmappa")
        entry = ttk.Entry(row, textvariable=self.vars["folder"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.controls.append(entry)
        button = self._button(row, "Tallózás", lambda: self._browse("folder"))
        button.pack(side="left")
        self.controls.append(button)
        row = tk.Frame(paths, bg=c["mantle"])
        row.pack(fill="x", pady=(0, 6))
        for title, source in (("Fordítás Output mappája", lambda: self.host.output_folder.get()),
                              ("Kijelölt sorozat mappája", lambda: self.host.series_folder.get())):
            button = self._button(row, title, lambda f=source: self._use_source(f))
            button.pack(side="left", padx=(0, 6))
            self.controls.append(button)
        row = self.host._row(paths, "Kimeneti mappa")
        entry = ttk.Entry(row, textvariable=self.vars["destination"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.controls.append(entry)
        for text, command in (("Tallózás", lambda: self._browse("destination")),
                              ("Automatikus", lambda: self.vars["destination"].set(""))):
            button = self._button(row, text, command)
            button.pack(side="left", padx=(0, 4))
            self.controls.append(button)
        self._hint(paths, textvariable=self.output_hint)
        options = tk.Frame(paths, bg=c["mantle"])
        options.pack(fill="x", pady=(9, 0))
        for text, name in (("Almappák feldolgozása", "process_subfolders"),
                           ("Feldolgozott fejezetek kihagyása", "skip_existing")):
            check = ttk.Checkbutton(options, text=text, variable=self.vars[name])
            check.pack(side="left", padx=(0, 16))
            self.controls.append(check)

        work = self.host._card(self.page, "Feldolgozás")
        actions = tk.Frame(work, bg=c["mantle"])
        actions.pack(fill="x")
        self.start_btn = self._button(actions, "▶  Összefűzés indítása", self.start, "Primary.TButton")
        self.start_btn.pack(side="left", padx=(0, 7))
        self.stop_btn = self._button(actions, "■  Leállítás", self.stop, "Danger.TButton", state="disabled")
        self.stop_btn.pack(side="left", padx=(0, 7))
        self.open_btn = self._button(actions, "Kimenet megnyitása", self.open_output, state="disabled")
        self.open_btn.pack(side="left", padx=(0, 7))
        self.summary_btn = self._button(actions, "Összesítés", self.show_summary, state="disabled")
        self.summary_btn.pack(side="left")
        self.status_label = self._label(work, textvariable=self.status, fg=c["lavender"],
                                        font=("Segoe UI", 10, "bold"), justify="left")
        self.status_label.pack(fill="x", pady=(11, 5))
        self.status_label.bind("<Configure>", lambda e: self.status_label.configure(wraplength=max(100, e.width-2)))
        self.progress = ttk.Progressbar(work, mode="determinate", maximum=100, style="Total.Horizontal.TProgressbar")
        self.progress.pack(fill="x", pady=(0, 10))
        metrics = tk.Frame(work, bg=c["mantle"])
        metrics.pack(fill="x")
        for idx, (title, color) in enumerate((("Sikeres fejezet", "green"), ("Kihagyott", "yellow"),
                                              ("Hibás", "red"), ("Elkészült PNG", "project_blue"))):
            metrics.grid_columnconfigure(idx, weight=1, uniform="joiner")
            tile = tk.Frame(metrics, bg=c["surface0"])
            tile.grid(row=0, column=idx, sticky="nsew", padx=(0, 6) if idx < 3 else 0)
            self._label(tile, title, bg=c["surface0"], fg=c["subtext0"], font=("Segoe UI", 9)).pack(fill="x", padx=10, pady=(7, 1))
            self._label(tile, textvariable=self.counts[idx], bg=c["surface0"], fg=c[color],
                        font=("Segoe UI", 17, "bold")).pack(fill="x", padx=10, pady=(0, 7))
        self._hint(work, "Helyi képfeldolgozás, nem használ Torii vagy GPT kreditet. A forrásképek változatlanok maradnak.")

        logcard = self.host._card(self.page, "Összefűzési napló")
        self._button(logcard, "Napló törlése", self.clear_log).pack(anchor="e", pady=(0, 6))
        frame = tk.Frame(logcard, bg=c["crust"])
        frame.pack(fill="both", expand=True)
        scroll = ttk.Scrollbar(frame, orient="vertical")
        self.log = tk.Text(frame, height=13, bg=c["crust"], fg=c["text"], wrap="word",
                           relief="flat", padx=10, pady=8, font=("Consolas", 10),
                           yscrollcommand=scroll.set, state="disabled")
        scroll.configure(command=self.log.yview)
        scroll.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)
        for tag, color in (("ok", "green"), ("skip", "yellow"), ("error", "red"),
                           ("info", "project_blue"), ("heading", "mauve")):
            self.log.tag_configure(tag, foreground=c[color])
        self.write("Készen áll. Válassz forrásmappát és összeillesztési módot.", "info")

    def _height_value(self):
        try:
            height = int(self.vars["max_height"].get())
            return height if 1 <= height <= engine.MAX_HEIGHT_LIMIT else None
        except ValueError:
            return None

    def get_settings(self):
        height = self._height_value()
        if height is not None:
            self.last_valid_height = height
        else:
            height = self.last_valid_height
            self.vars["max_height"].set(str(height))
        data = {name: var.get() for name, var in self.vars.items()}
        data["max_height"] = height
        return engine.normalize_settings(data)

    def load_settings(self, data):
        values = engine.normalize_settings(data) if isinstance(data, dict) else engine.legacy_settings()
        if values["folder"] == "Nincs kiválasztva":
            values["folder"] = ""
        self.last_valid_height = values["max_height"]
        for name, value in values.items():
            self.vars[name].set(value)
        self._update_controls()
        self._update_output_hint()

    def _update_output_hint(self):
        dest = self.vars["destination"].get().strip()
        src = self.vars["folder"].get().strip()
        value = dest or (str(Path(src) / engine.OUTPUT_FOLDER) if src else engine.OUTPUT_FOLDER)
        self.output_hint.set(f"Kimenet: {value}   ·   A forrás relatív mappaszerkezete megmarad.")

    def _select_mode(self, mode):
        if not self.busy:
            self.vars["mode"].set(mode)

    def _update_controls(self):
        mode = self.vars["mode"].get()
        for widget in self.controls:
            widget.configure(state="disabled" if self.busy else "normal")
        c = self.colors
        for name, (row, mark, radio, selected, hint, colored) in self.mode_rows.items():
            active = name == mode
            bg = "#352848" if active else c["mantle"]
            row.configure(highlightbackground=c["blue"] if active else c["border"])
            for widget in colored:
                widget.configure(bg=bg)
            mark.configure(bg=c["lavender"] if active else bg)
            radio.configure(bg=bg, activebackground=bg, highlightbackground=bg,
                            selectcolor=c["primary"] if active else c["surface0"],
                            fg=c["text"] if active else c["subtext1"],
                            font=("Segoe UI", 10, "bold" if active else "normal"))
            selected.configure(text="✓ Kiválasztva" if active else "")
            hint.configure(fg=c["subtext1"] if active else c["overlay1"])
        for name, scale in self.scales.items():
            active = name == mode
            scale.configure(state="normal" if not self.busy and active else "disabled",
                            bg="#352848" if active else c["mantle"],
                            fg=c["lavender"] if active else c["overlay1"],
                            troughcolor=c["surface2"] if active else c["surface0"])
        self.height_entry.configure(state="normal" if not self.busy and mode == "max" else "disabled")
        self.start_btn.configure(state="disabled" if self.busy else "normal")
        self.stop_btn.configure(state="normal" if self.busy and not self.stop_event.is_set() else "disabled")
        self.open_btn.configure(state="normal" if not self.busy and self.output_dir and self.output_dir.is_dir() else "disabled")
        self.summary_btn.configure(state="normal" if not self.busy and self.last_summary else "disabled")

    def _browse(self, name):
        if self.busy:
            return
        value = self.vars[name].get()
        chosen = filedialog.askdirectory(parent=self.root,
                                         title="Forrásmappa kiválasztása" if name == "folder" else "Kimeneti mappa kiválasztása",
                                         initialdir=value if value and Path(value).is_dir() else None)
        if chosen:
            self.vars[name].set(chosen)

    def _use_source(self, get):
        if self.busy:
            return
        path = get().strip()
        if not path:
            messagebox.showwarning("Képösszefűző", "A kiválasztott mappa még nincs megadva.", parent=self.root)
            return
        self.vars["folder"].set(path)

    def write(self, text, tag=""):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")
        self.log.configure(state="disabled")

    def clear_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def start(self):
        if self.busy:
            return
        if self.host._is_translation_running():
            messagebox.showwarning("Képösszefűző", "Várd meg a fordítás végét, hogy ne dolgozzunk ugyanazokon a képeken.", parent=self.root)
            return
        if self.vars["mode"].get() == "max" and self._height_value() is None:
            messagebox.showwarning("Képösszefűző",
                                   "Adj meg 1 és 1 000 000 közötti egész pixelmagasságot.",
                                   parent=self.root)
            self.height_entry.focus_set()
            return
        settings = self.get_settings()
        if not settings["folder"].strip():
            messagebox.showwarning("Képösszefűző", "Válassz ki egy forrásmappát.", parent=self.root)
            return
        self.stop_event.clear()
        self.busy = True
        self.last_summary = None
        self.output_dir = None
        self.progress.configure(value=0)
        for var in self.counts:
            var.set("0")
        self.status.set("Képmappák felmérése…")
        self._update_controls()
        self.write("\nÖsszefűzés indítása", "heading")

        # A háttérszál csak egyszerű adatokat és fájlokat kezel; Tk-hoz nem nyúl.
        def work():
            emit = lambda kind, data: self.events.put((kind, data))
            try:
                plan = engine.plan_jobs(settings, self.stop_event)
                emit("plan", plan)
                result = engine.run_plan(plan, settings["skip_existing"], self.stop_event, emit)
                emit("done", result)
            except engine.ProcessingStopped:
                emit("stopped", None)
            except Exception as error:
                emit("error", str(error))
        try:
            threading.Thread(target=work, daemon=True, name="Padli-Keposszefuzo").start()
        except RuntimeError as error:
            self._end("Az összefűzés nem indult el.", str(error))
            return
        self.root.after(50, self._poll)

    def _poll(self):
        for _ in range(200):
            try:
                kind, data = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "plan":
                self.output_dir = data.output
                self.write(f"Fejezetmappák: {len(data.jobs)} | Forrásképek: {data.input_count} | Várható kimenet: {data.output_count}", "info")
                if not self.stop_event.is_set():
                    self.status.set(f"Feldolgozás – {len(data.jobs)} mappa")
            elif kind == "log":
                self.write(*data)
            elif kind == "progress":
                done, total, label = data
                percent = min(100, 100*done/max(1, total))
                self.progress.configure(value=percent)
                self.status.set(f"{percent:.0f}% – {label}" if not self.stop_event.is_set() else f"{percent:.0f}% – Leállítás folyamatban…")
            elif kind == "counts":
                for var, count in zip(self.counts, data):
                    var.set(str(count))
            elif kind == "done":
                self.last_summary = data
                heading = "Megszakítva" if data.stopped else "Befejezve"
                if data.errors:
                    heading += " – hibákkal"
                for var, count in zip(self.counts, (len(data.good), len(data.skipped), len(data.errors), data.outputs)):
                    var.set(str(count))
                tag = "heading"
                section_tags = {
                    "Sikeres fejezetek:": "ok",
                    "Kihagyott fejezetek:": "skip",
                    "Hibás fejezetek:": "error",
                    "Megszakított vagy el nem indított fejezetek:": "info",
                }
                for index, line in enumerate(data.lines().splitlines()):
                    if line in section_tags:
                        tag = section_tags[line]
                    elif index == 1:
                        tag = "info"
                    self.write(line, "info" if line == "Nincs" else tag)
                if not data.stopped:
                    self.progress.configure(value=100)
                self._end(heading)
                return
            elif kind == "stopped":
                self._end("Megszakítva – a felmérés leállt.")
                return
            elif kind == "error":
                self._end("Hiba – az összefűzés nem fejeződött be.", data)
                return
        if self.busy:
            self.root.after(50, self._poll)

    def _end(self, status, error=None):
        self.busy = False
        self.status.set(status)
        if error:
            self.write("HIBA: " + error, "error")
            messagebox.showwarning("Képösszefűző", error, parent=self.root)
        self._update_controls()

    def stop(self):
        if self.busy and not self.stop_event.is_set():
            self.stop_event.set()
            self.stop_btn.configure(state="disabled")
            self.status.set("Leállítás folyamatban…")
            self.write("Leállítás: az aktuális képművelet után biztonságosan megszakad.", "skip")

    def open_output(self):
        if not self.output_dir or not self.output_dir.is_dir():
            return
        try:
            if os.name == "nt":
                os.startfile(str(self.output_dir))
            else:
                subprocess.Popen(["xdg-open", str(self.output_dir)])
        except OSError as error:
            messagebox.showerror("Kimenet megnyitása", str(error), parent=self.root)

    def show_summary(self):
        result = self.last_summary
        if result is None:
            return
        c = self.colors
        self.host._show_series_result("Képösszefűzés – összesítés", [
            ("Sikeres", str(len(result.good)), c["green"]),
            ("Kihagyott", str(len(result.skipped)), c["yellow"]),
            ("Hibás", str(len(result.errors)), c["red"]),
            ("Hátralévő", str(len(result.pending)), c["project_blue"]),
        ], result.lines(), bool(result.errors or result.stopped))
