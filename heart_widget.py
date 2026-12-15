"""
Floating heart-rate widget.

- Small always-on-top box in the bottom-right corner shows your BPM while you work.
- If your heart rate stays too high, a red warning appears in the middle of the screen.

Install:  pip install pyserial
Run:      python heart_widget.py                  (auto-detects the Arduino)
          python heart_widget.py --port COM4
          python heart_widget.py --high 60        (test the warning at your resting rate)
          python heart_widget.py --simulate       (no hardware: fake BPM that rises and falls)
          pythonw heart_widget.py                 (Windows: run with no console window)

Widget:  drag with the left mouse button to move it, right-click for Quit.
Warning: click the button to hide it for 60 seconds.
"""
import argparse
import collections
import queue
import random
import threading
import time
import tkinter as tk

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None

# ---------------- Settings ----------------
HIGH_BPM = 120          # warn above this. Pick a sensible value for the user.
CLEAR_MARGIN = 10       # warning clears when average drops below HIGH_BPM - this
READINGS_NEEDED = 5     # consecutive high readings before warning
NO_SIGNAL_SECONDS = 8   # no beat for this long = no signal
SNOOZE_SECONDS = 60
MIN_VALID, MAX_VALID = 30, 220

WIDGET_W, WIDGET_H = 190, 90
MARGIN_RIGHT, MARGIN_BOTTOM = 20, 70   # bottom margin leaves room for the taskbar

BG_NORMAL = "#102a43"
BG_NOSIGNAL = "#334e68"
BG_HIGH = "#b00020"
# ------------------------------------------


def find_arduino_port():
    for p in list_ports.comports():
        text = f"{p.description} {p.manufacturer}".lower()
        if any(k in text for k in ("arduino", "ch340", "usb serial", "usb-serial", "cp210", "ftdi")):
            return p.device
    ports = list(list_ports.comports())
    return ports[0].device if ports else None


def serial_reader(port, out_q):
    while True:
        try:
            with serial.Serial(port, 115200, timeout=1) as ser:
                while True:
                    line = ser.readline().decode(errors="ignore").strip()
                    if line.startswith("BPM:"):
                        try:
                            out_q.put(int(line[4:]))
                        except ValueError:
                            pass
        except (serial.SerialException, OSError):
            time.sleep(2)


def simulator(out_q):
    t0 = time.time()
    while True:
        t = (time.time() - t0) % 70
        base = 135 if 15 <= t < 45 else 72
        out_q.put(base + random.randint(-2, 2))
        time.sleep(1)


class App:
    def __init__(self, root, data_q, high_bpm):
        self.root, self.q, self.high = root, data_q, high_bpm
        self.readings = collections.deque(maxlen=READINGS_NEEDED)
        self.last_beat = 0.0
        self.current = 0
        self.alarm = False
        self.snooze_until = 0.0
        self.flash = False
        self.popup = None
        self.popup_widgets = []
        self._drag = (0, 0)

        # ---- floating widget ----
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-alpha", 0.93)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{WIDGET_W}x{WIDGET_H}+{sw - WIDGET_W - MARGIN_RIGHT}+{sh - WIDGET_H - MARGIN_BOTTOM}")
        root.configure(bg=BG_NOSIGNAL)

        self.bpm_lbl = tk.Label(root, text="--", font=("Segoe UI", 34, "bold"),
                                fg="white", bg=BG_NOSIGNAL)
        self.bpm_lbl.pack(expand=True, pady=(6, 0))
        self.unit_lbl = tk.Label(root, text="no signal", font=("Segoe UI", 10),
                                 fg="#d9e2ec", bg=BG_NOSIGNAL)
        self.unit_lbl.pack(pady=(0, 6))
        self.widget_parts = [root, self.bpm_lbl, self.unit_lbl]

        menu = tk.Menu(root, tearoff=0)
        menu.add_command(label="Quit", command=root.destroy)
        for w in self.widget_parts:
            w.bind("<ButtonPress-1>", self.drag_start)
            w.bind("<B1-Motion>", self.drag_move)
            w.bind("<Button-3>", lambda e, m=menu: m.tk_popup(e.x_root, e.y_root))

        self.tick()

    # ---- dragging ----
    def drag_start(self, e):
        self._drag = (e.x_root - self.root.winfo_x(), e.y_root - self.root.winfo_y())

    def drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._drag[0]}+{e.y_root - self._drag[1]}")

    # ---- colours ----
    def paint_widget(self, bg):
        for w in self.widget_parts:
            w.configure(bg=bg)

    # ---- warning pop-up ----
    def show_popup(self):
        if self.popup is not None:
            return
        p = tk.Toplevel(self.root)
        p.overrideredirect(True)
        p.attributes("-topmost", True)
        w, h = 760, 460
        sw, sh = p.winfo_screenwidth(), p.winfo_screenheight()
        p.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
        p.configure(bg="#b00020")

        title = tk.Label(p, text="WARNING: HEART RATE VERY HIGH", font=("Segoe UI", 28, "bold"),
                         fg="white", bg="#b00020")
        title.pack(pady=(30, 5))
        self.pop_bpm = tk.Label(p, text="", font=("Segoe UI", 54, "bold"), fg="white", bg="#b00020")
        self.pop_bpm.pack()
        msg = tk.Label(p, text="Stop what you are doing and REST now.\n\n"
                               "If you feel chest pain, dizziness, faintness\n"
                               "or shortness of breath, CALL 999.",
                       font=("Segoe UI", 20, "bold"), fg="white", bg="#b00020", justify="center")
        msg.pack(pady=10)
        btn = tk.Button(p, text="I'm OK - hide for 60 seconds", font=("Segoe UI", 14),
                        command=self.dismiss, padx=12, pady=6)
        btn.pack(pady=15)

        self.popup = p
        self.popup_widgets = [p, title, self.pop_bpm, msg]

    def close_popup(self):
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None
            self.popup_widgets = []

    def dismiss(self):
        self.snooze_until = time.time() + SNOOZE_SECONDS
        self.alarm = False
        self.close_popup()

    # ---- main loop ----
    def tick(self):
        now = time.time()
        while not self.q.empty():
            bpm = self.q.get()
            if MIN_VALID <= bpm <= MAX_VALID:
                self.readings.append(bpm)
                self.last_beat = now
                self.current = bpm

        signal_ok = (now - self.last_beat) < NO_SIGNAL_SECONDS
        full = len(self.readings) == READINGS_NEEDED
        is_high = signal_ok and full and min(self.readings) > self.high

        # widget display
        if not signal_ok:
            if not self.alarm:
                self.readings.clear()
            self.bpm_lbl.config(text="--")
            self.unit_lbl.config(text="no signal")
            self.paint_widget(BG_NOSIGNAL)
        else:
            self.bpm_lbl.config(text=str(self.current))
            self.unit_lbl.config(text="BPM  HIGH" if is_high else "BPM")
            self.paint_widget(BG_HIGH if is_high else BG_NORMAL)

        # alarm logic
        if is_high and not self.alarm and now > self.snooze_until:
            self.alarm = True
            self.show_popup()
        elif self.alarm and signal_ok and full and \
                sum(self.readings) / len(self.readings) < self.high - CLEAR_MARGIN:
            self.alarm = False
            self.close_popup()

        # pop-up: keep on top, flash, show current BPM
        if self.popup is not None:
            self.flash = not self.flash
            bg = "#b00020" if self.flash else "#ff1a1a"
            for w in self.popup_widgets:
                w.configure(bg=bg)
            self.pop_bpm.config(text=f"{self.current} BPM" if signal_ok else "-- BPM")
            self.popup.lift()
            self.popup.attributes("-topmost", True)

        self.root.lift()
        self.root.after(500, self.tick)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", help="serial port, e.g. COM4")
    ap.add_argument("--high", type=int, default=HIGH_BPM, help="warning threshold in BPM")
    ap.add_argument("--simulate", action="store_true", help="test without hardware")
    args = ap.parse_args()

    data_q = queue.Queue()
    if args.simulate:
        threading.Thread(target=simulator, args=(data_q,), daemon=True).start()
    else:
        if serial is None:
            raise SystemExit("Please run:  pip install pyserial")
        port = args.port or find_arduino_port()
        if not port:
            raise SystemExit("No serial port found. Plug in the board or use --port.")
        print("Using", port)
        threading.Thread(target=serial_reader, args=(port, data_q), daemon=True).start()

    root = tk.Tk()
    App(root, data_q, args.high)
    root.mainloop()


if __name__ == "__main__":
    main()
