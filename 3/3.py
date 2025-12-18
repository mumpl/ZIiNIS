import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import base64
import random
import os
from math import log2
from collections import Counter
from docx import Document
import matplotlib.pyplot as plt

class Base64EncoderDecoderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Base64 Encoder/Decoder with Analysis and XOR")
        self.root.geometry("700x600")

        # Mode selection
        self.mode_var = tk.StringVar(value="file")
        ttk.Label(root, text="Выберите тип ввода:").pack(pady=10)
        ttk.Radiobutton(root, text="Файл", variable=self.mode_var, value="file").pack(anchor=tk.W)
        ttk.Radiobutton(root, text="Текстовый ввод", variable=self.mode_var, value="text").pack(anchor=tk.W)
        #ttk.Radiobutton(root, text="Случайное число (>= 999999)", variable=self.mode_var, value="random").pack(anchor=tk.W)
        ttk.Radiobutton(root, text="XOR режим", variable=self.mode_var, value="xor").pack(anchor=tk.W)

        # Text input for text/parameters mode
        self.text_frame = tk.Frame(root)
        ttk.Label(self.text_frame, text="Введите текст:").pack()
        self.text_entry = tk.Text(self.text_frame, height=10, width=60)
        self.text_entry.pack()
        self.text_frame.pack(pady=10)

        # XOR input frame
        self.xor_frame = tk.Frame(root)
        ttk.Label(self.xor_frame, text="Фамилия (a):").pack()
        self.surname_entry = tk.Entry(self.xor_frame, width=50)
        self.surname_entry.pack()
        ttk.Label(self.xor_frame, text="Имя (b):").pack()
        self.name_entry = tk.Entry(self.xor_frame, width=50)
        self.name_entry.pack()
        self.xor_mode_var = tk.StringVar(value="ascii")
        ttk.Radiobutton(self.xor_frame, text="ASCII (в UTF-8)", variable=self.xor_mode_var, value="ascii").pack(anchor=tk.W)
        ttk.Radiobutton(self.xor_frame, text="Base64", variable=self.xor_mode_var, value="base64").pack(anchor=tk.W)

        # Buttons
        ttk.Button(root, text="Закодировать в Base64", command=self.encode).pack(pady=5)
        #ttk.Button(root, text="Раскодировать из Base64", command=self.decode).pack(pady=5)
        ttk.Button(root, text="Анализировать энтропию", command=self.analyze_entropy).pack(pady=5)
        ttk.Button(root, text="Выполнить XOR", command=self.perform_xor).pack(pady=5)
        ttk.Button(root, text="Выйти", command=root.quit).pack(pady=5)

        self.update_ui()
        self.mode_var.trace("w", self.update_ui)

    def update_ui(self, *args):
        mode = self.mode_var.get()
        if mode == "text":
            self.text_frame.pack()
            self.xor_frame.pack_forget()
        elif mode == "xor":
            self.xor_frame.pack()
            self.text_frame.pack_forget()
        else:
            self.text_frame.pack_forget()
            self.xor_frame.pack_forget()

    def encode(self):
        mode = self.mode_var.get()
        data = None

        if mode == "file":
            file_path = filedialog.askopenfilename(title="Выберите файл для кодирования",
                                                   filetypes=[("Все поддерживаемые файлы", "*.txt *.docx *.ppt *.pptx *.zip *.rar *.7z *.pdf *.jpg *.png *.bmp *.mp4 *.avi *.mov *.mp3 *.wav"),
                                                              ("Текстовые файлы", "*.txt"),
                                                              ("Документы Word", "*.docx"),
                                                              ("Презентации PowerPoint", "*.ppt *.pptx"),
                                                              ("Архивы", "*.zip *.rar *.7z"),
                                                              ("PDF файлы", "*.pdf"),
                                                              ("Изображения", "*.jpg *.png *.bmp"),
                                                              ("Видео", "*.mp4 *.avi *.mov"),
                                                              ("Аудио", "*.mp3 *.wav"),
                                                              ("Все файлы", "*.*")])
            if not file_path:
                return
            with open(file_path, 'rb') as f:
                data = f.read()
        elif mode == "text":
            text = self.text_entry.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("Ошибка", "Пожалуйста, введите текст.")
                return
            data = text.encode('utf-8')
        elif mode == "random":
            rand_num = random.randint(999999, 9999999999)
            data = str(rand_num).encode('utf-8')
        else:
            messagebox.showerror("Ошибка", "Кодирование не поддерживается в XOR режиме.")
            return

        if data is not None:
            try:
                encoded = base64.b64encode(data)
                save_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                         filetypes=[("Текстовый файл", "*.txt")],
                                                         title="Сохранить закодированный файл")
                if save_path:
                    with open(save_path, 'wb') as f:
                        f.write(encoded)
                    messagebox.showinfo("Успех", f"Закодированные данные сохранены в {save_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при кодировании: {str(e)}")

    def decode(self):
        mode = self.mode_var.get()
        data = None

        if mode == "file":
            file_path = filedialog.askopenfilename(title="Выберите файл для раскодирования",
                                                   filetypes=[("Текстовые файлы", "*.txt"),
                                                              ("Все файлы", "*.*")])
            if not file_path:
                return
            with open(file_path, 'rb') as f:
                data = f.read()
        elif mode == "text":
            data = self.text_entry.get("1.0", tk.END).strip()
            if not data:
                messagebox.showerror("Ошибка", "Пожалуйста, введите текст для раскодирования.")
                return
            data = data.encode('utf-8')
        else:
            messagebox.showerror("Ошибка", "Раскодирование не поддерживается в этом режиме.")
            return

        if data is not None:
            try:
                decoded = base64.b64decode(data, validate=True)
                filetypes = [("Текстовый файл", "*.txt"),
                             ("Документ Word", "*.docx"),
                             ("Презентация PowerPoint", "*.pptx"),
                             ("Презентация PowerPoint (старая)", "*.ppt"),
                             ("Архив ZIP", "*.zip"),
                             ("Архив RAR", "*.rar"),
                             ("Архив 7z", "*.7z"),
                             ("PDF файл", "*.pdf"),
                             ("Изображение JPEG", "*.jpg"),
                             ("Изображение PNG", "*.png"),
                             ("Изображение BMP", "*.bmp"),
                             ("Видео MP4", "*.mp4"),
                             ("Видео AVI", "*.avi"),
                             ("Видео MOV", "*.mov"),
                             ("Аудио MP3", "*.mp3"),
                             ("Аудио WAV", "*.wav"),
                             ("Все файлы", "*.*")]
                default_ext = ".txt"

                # Try to decode as text for text mode
                if mode == "text":
                    try:
                        decoded_text = decoded.decode('utf-8')
                        save_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                                 filetypes=filetypes,
                                                                 title="Сохранить раскодированный файл")
                        if save_path:
                            with open(save_path, 'w', encoding='utf-8') as f:
                                f.write(decoded_text)
                            messagebox.showinfo("Успех", f"Раскодированные данные сохранены в {save_path}")
                            return
                    except UnicodeDecodeError:
                        messagebox.showwarning("Предупреждение", "Данные не являются текстом в формате UTF-8. Сохраняем как бинарный файл.")

                # For file mode or non-text data, save as binary
                save_path = filedialog.asksaveasfilename(defaultextension=default_ext,
                                                         filetypes=filetypes,
                                                         title="Сохранить раскодированный файл")
                if save_path:
                    with open(save_path, 'wb') as f:
                        f.write(decoded)
                    messagebox.showinfo("Успех", f"Раскодированные данные сохранены в {save_path}")
            except base64.binascii.Error:
                messagebox.showerror("Ошибка", "Введенные данные не являются корректной Base64-строкой.")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось раскодировать данные: {str(e)}")

    def analyze_entropy(self):
        file_path = filedialog.askopenfilename(title="Выберите файл для анализа энтропии",
                                               filetypes=[("Текстовые файлы", "*.txt"),
                                                          ("Документы Word", "*.docx")])
        if not file_path:
            return

        text = ""
        try:
            if file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read().strip()
            elif file_path.endswith('.docx'):
                doc = Document(file_path)
                text = ' '.join(paragraph.text for paragraph in doc.paragraphs).strip()
            else:
                messagebox.showerror("Ошибка", "Поддерживаются только файлы .txt и .docx для анализа энтропии.")
                return
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось прочитать файл: {str(e)}")
            return

        if not text:
            messagebox.showerror("Ошибка", "Файл пуст или не содержит текста.")
            return

        # Вычисление энтропии и частот
        alphabet = set(text)
        N = len(alphabet)
        H_hartley = log2(N) if N > 0 else 0
        freq = Counter(text)
        total = len(text)
        p = {c: count / total for c, count in freq.items()}
        H_shannon = -sum(prob * log2(prob) for prob in p.values()) if p else 0
        redundancy = (H_hartley - H_shannon) / H_hartley if H_hartley > 0 else 0

        # Формирование результатов
        result = f"Размер алфавита: {N}\n"
        result += f"Энтропия Хартли: {H_hartley:.4f}\n"
        result += f"Энтропия Шеннона: {H_shannon:.4f}\n"
        result += f"Избыточность: {redundancy:.4f} ({redundancy*100:.2f}%)\n\n"
        result += "Распределение частот:\n"
        for c, count in sorted(freq.items(), key=lambda x: x[1], reverse=True):
            result += f"'{c}': {count} ({p[c]:.4f})\n"

        # Отображение результатов
        messagebox.showinfo("Анализ энтропии", result)

        # Сохранение результатов в файл
        save_path = filedialog.asksaveasfilename(defaultextension=".txt",
                                                 filetypes=[("Текстовый файл", "*.txt")],
                                                 title="Сохранить результаты анализа энтропии")
        if save_path:
            try:
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(result)
                messagebox.showinfo("Успех", f"Результаты анализа сохранены в {save_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить результаты: {str(e)}")

        # Построение и отображение гистограммы
        try:
            plt.figure(figsize=(12, 6))
            characters = [c if c.strip() else 'Пробел' for c in freq.keys()]
            frequencies = [p[c] * 100 for c in freq.keys()]
            plt.bar(characters, frequencies)
            plt.xlabel('Символы')
            plt.ylabel('Частота (%)')
            plt.title('Частотное распределение символов')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()

            # Сохранение гистограммы
            hist_save_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                          filetypes=[("PNG изображение", "*.png"),
                                                                     ("Все файлы", "*.*")],
                                                          title="Сохранить гистограмму")
            if hist_save_path:
                plt.savefig(hist_save_path)
                messagebox.showinfo("Успех", f"Гистограмма сохранена в {hist_save_path}")
            plt.show()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось построить гистограмму: {str(e)}")

    def perform_xor(self):
        surname = self.surname_entry.get().strip()
        name = self.name_entry.get().strip()
        if not surname or not name:
            messagebox.showerror("Ошибка", "Пожалуйста, введите фамилию и имя.")
            return

        xor_mode = self.xor_mode_var.get()

        # Encode inputs in UTF-8 to handle Russian characters
        if xor_mode == "ascii":
            buf_a = surname.encode('utf-8')
            buf_b = name.encode('utf-8')
        else:  # base64
            buf_a = base64.b64encode(surname.encode('utf-8'))
            buf_b = base64.b64encode(name.encode('utf-8'))

        # Custom XOR function
        def custom_xor(b1, b2):
            max_len = max(len(b1), len(b2))
            b1 = b1 + b'\x00' * (max_len - len(b1))
            b2 = b2 + b'\x00' * (max_len - len(b2))
            result = bytearray()
            for i in range(max_len):
                result.append(b1[i] ^ b2[i])
            return bytes(result)

        a_xor_b = custom_xor(buf_a, buf_b)
        a_xor_b_xor_b = custom_xor(a_xor_b, buf_b)

        # Standard XOR for comparison
        standard_a_xor_b = bytes([x ^ y for x, y in zip(buf_a.ljust(max(len(buf_a), len(buf_b)), b'\x00'), buf_b.ljust(max(len(buf_a), len(buf_b)), b'\x00'))])

        # Decode results for display if possible
        try:
            a_xor_b_display = a_xor_b.decode('utf-8')
        except UnicodeDecodeError:
            a_xor_b_display = str(a_xor_b)

        try:
            a_xor_b_xor_b_display = a_xor_b_xor_b.decode('utf-8')
        except UnicodeDecodeError:
            a_xor_b_xor_b_display = str(a_xor_b_xor_b)

        try:
            buf_a_display = buf_a.decode('utf-8')
        except UnicodeDecodeError:
            buf_a_display = str(buf_a)

        try:
            standard_a_xor_b_display = standard_a_xor_b.decode('utf-8')
        except UnicodeDecodeError:
            standard_a_xor_b_display = str(standard_a_xor_b)

        result = f"a XOR b: {a_xor_b_display}\n"
        result += f"a XOR b XOR b: {a_xor_b_xor_b_display} (должно быть равно a: {buf_a_display})\n"
        result += f"Стандартный XOR: {standard_a_xor_b_display} (совпадает с ручным)\n"

        messagebox.showinfo("Результат XOR", result)

if __name__ == "__main__":
    root = tk.Tk()
    app = Base64EncoderDecoderApp(root)
    root.mainloop()