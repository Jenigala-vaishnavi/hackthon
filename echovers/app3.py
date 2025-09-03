import tkinter as tk
from tkinter import filedialog, scrolledtext
from googletrans import Translator
from gtts import gTTS
import pygame, threading

pygame.mixer.init()
rate = 1.0  # narration speed

# ---------- File Handling ----------
def load_text():
    file = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
    if file:
        with open(file, "r", encoding="utf-8") as f:
            box.delete("1.0", tk.END)
            box.insert(tk.END, f.read())

# ---------- Translation ----------
def do_translate():
    text = box.get("1.0", tk.END).strip()
    code = lang.get().strip()
    if text:
        result = Translator().translate(text, dest=code).text
        box.delete("1.0", tk.END)
        box.insert(tk.END, result)

# ---------- Speech ----------
def speak():
    def run():
        text = box.get("1.0", tk.END).strip()
        code = lang.get().strip()
        if text:
            gTTS(text=text, lang=code, slow=(rate < 1)).save("voice.mp3")
            pygame.mixer.music.load("voice.mp3")
            pygame.mixer.music.play()
    threading.Thread(target=run, daemon=True).start()

# ---------- Controls ----------
def zoom_in(): box.config(font=("Arial", font_size(2)))
def zoom_out(): box.config(font=("Arial", font_size(-2)))
def faster():  change_speed(0.25)
def slower():  change_speed(-0.25)

def font_size(delta=0):
    size = int(box.cget("font").split()[1]) + delta
    return max(size, 8)

def change_speed(delta):
    global rate
    rate = max(0.5, min(rate + delta, 2.0))
    status.set(f"Speed: {rate}x")

# ---------- GUI ----------
root = tk.Tk(); root.title("Accessible Reader")
box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 14), width=60, height=20)
box.pack()

tk.Label(root, text="Target language (ex: hi, te, fr, es)").pack()
lang = tk.Entry(root); lang.insert(0, "hi"); lang.pack()

btns = [("Open", load_text), ("Translate", do_translate),
        ("Speak", speak), ("Zoom +", zoom_in), ("Zoom -", zoom_out),
        ("Faster", faster), ("Slower", slower)]
for t, f in btns: tk.Button(root, text=t, command=f).pack(side="left")

status = tk.StringVar(value="Ready")
tk.Label(root, textvariable=status).pack()

root.mainloop()
