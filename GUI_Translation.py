import tkinter as tk
from tkinter import ttk, messagebox
from googletrans import Translator
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
import os
import random
import threading

r = sr.Recognizer()
recording = False  # Global flag to control recording

lang_dict = {
    "English": "en", "Spanish": "es", "Chinese": "zh-cn", "Hindi": "hi",
    "Arabic": "ar", "French": "fr", "Urdu": "ur", "Bengali": "bn",
    "Russian": "ru", "Portuguese": "pt", "Korean": "ko"
}


def record_text():
    global recording
    try:
        with sr.Microphone() as source2:
            r.adjust_for_ambient_noise(source2, duration=1)
            status_label.config(text="Listening...")
            audio2 = r.listen(source2, timeout=5, phrase_time_limit=7)
            status_label.config(text="Recognizing...")
            if not recording:
                return None  # If stopped early
            MyText = r.recognize_google(audio2)
            return MyText
    except sr.WaitTimeoutError:
        status_label.config(text="Timeout: No speech detected.")
    except sr.RequestError as e:
        status_label.config(text=f"API error {e}")
    except sr.UnknownValueError:
        status_label.config(text="Could not understand audio.")
    return None


def speak(text, lang_code):
    try:
        filename = f"translated_{random.randint(1000, 9999)}.mp3"
        tts = gTTS(text=text, lang=lang_code)
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        messagebox.showerror("Speaking Error", str(e))


def output_text(text):
    with open("output.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n")


def translate_func():
    global recording
    original_entry.delete("1.0", tk.END)
    translated_entry.config(state="normal")
    translated_entry.delete("1.0", tk.END)

    status_label.config(text="Recording...")
    text = record_text()
    if text:
        original_entry.insert(tk.END, "\n" + text + "\n", "center")
        if mode_var.get() == "translate":
            lang_name = language_combo.get()
            lang_code = lang_dict.get(lang_name)
            if not lang_code or lang_name == "Select Language":
                messagebox.showerror("Error", "Select a language to translate.")
                return
            translator = Translator()
            result = translator.translate(text, dest=lang_code)
            translated_entry.insert(tk.END, "\n" + result.text + "\n", "center")
            translated_entry.config(state="disabled")
            output_text(result.text)
            speak(result.text, lang_code)
        else:
            output_text(text)
    else:
        translated_entry.config(state="disabled")
    status_label.config(text="Done.")
    start_btn.config(state="normal")  # Re-enable Start button


def start_recording():
    global recording
    recording = True
    start_btn.config(state="disabled")
    stop_btn.config(state="normal")
    threading.Thread(target=translate_func).start()


def stop_recording():
    global recording
    recording = False
    stop_btn.config(state="disabled")
    status_label.config(text="Stopped.")


def update_mode_view():
    if mode_var.get() == "translate":
        translated_label.grid(row=0, column=1, sticky="w")
        translated_entry.grid(row=1, column=1, padx=10, pady=5)
        language_combo.configure(state="readonly")
    else:
        translated_label.grid_forget()
        translated_entry.grid_forget()
        language_combo.configure(state="disabled")


root = tk.Tk()
root.title("Speech Translator")
root.geometry("900x450")
root.configure(bg="#202124")

mode_var = tk.StringVar(value="voice")

style = ttk.Style()
style.configure("TButton", font=("Times New Roman", 12), padding=6)
style.configure("TRadiobutton", font=("Times New Roman", 12))
style.configure("TLabel", font=("Times New Roman", 12), background="#202124", foreground="white")
style.configure("TEntry", font=("Times New Roman", 12))
style.configure("TCombobox", font=("Times New Roman", 12), paddying = (5, 10))

mode_frame = tk.Frame(root, bg="#202124")
mode_frame.pack(pady=10)
ttk.Label(mode_frame, text="Mode: ").pack(side="left", padx=5)
ttk.Radiobutton(mode_frame, text="Voice to Text ", variable=mode_var, value="voice", command=update_mode_view).pack(side="left", padx=5)
ttk.Radiobutton(mode_frame, text="Translate  ", variable=mode_var, value="translate", command=update_mode_view).pack(side="left", padx=5)

lang_frame = tk.Frame(root, bg="#202124")
lang_frame.pack(pady=10)
tk.Label(lang_frame, text="English", font=("Times New Roman", 12), bg="white", fg="grey", width=18, height=2, relief="groove").pack(side="left", padx=10)
tk.Label(lang_frame, text="↔", font=("Times New Roman", 14), bg="#202124", fg="white").pack(side="left")
language_combo = ttk.Combobox(lang_frame, values=["Select Language"] + list(lang_dict.keys()), state="readonly", width=20)
language_combo.set("Select Language")
language_combo.pack(side="left", padx=10, ipady=10)

text_frame = tk.Frame(root, bg="#202124")
text_frame.pack(pady=10, padx=10)

tk.Label(text_frame, text="Recognized Text", font=("Times New Roman", 12), bg="#202124", fg="white").grid(row=0, column=0, sticky="w")
original_entry = tk.Text(text_frame, font=("Times New Roman", 14), width=40, height=10, bg="#303134", fg="white", insertbackground="white")
original_entry.grid(row=1, column=0, padx=10, pady=5)
original_entry.tag_configure("center", justify="center")

translated_entry = tk.Text(text_frame, font=("Times New Roman", 14), width=40, height=10, bg="#303134", fg="white", insertbackground="white", state="disabled")
translated_label = tk.Label(text_frame, text="Translation", font=("Times New Roman", 12), bg="#202124", fg="white")
translated_entry.tag_configure("center", justify="center")

button_frame = tk.Frame(root, bg="#202124")
button_frame.pack(pady=10)

start_btn = ttk.Button(button_frame, text="Start Recording", command=start_recording)
start_btn.pack(side="left", padx=10)

stop_btn = ttk.Button(button_frame, text="Stop Recording", state="disabled", command=stop_recording)
stop_btn.pack(side="left", padx=10)

status_label = tk.Label(root, text="", bg="#202124", fg="#9aa0a6", font=("Times New Roman", 12, "italic"))
status_label.pack(pady=5)

update_mode_view()
root.mainloop()
