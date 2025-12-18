import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import math
from collections import Counter
import csv
import matplotlib.pyplot as plt


LATIN_ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
CYRILLIC_ALPHABET = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'


def calculate_entropy_and_probs(text, alphabet):
    text = text.lower()
    counts = Counter(c for c in text if c in alphabet)
    total = sum(counts.values())
    if total == 0:
        return 0, {}, {}
    probs = {c: count / total for c, count in counts.items()}
    entropy = -sum(p * math.log2(p) for p in probs.values() if p > 0)
    return entropy, probs, counts


def calculate_binary_entropy(text):
    bytes_data = text.encode('utf-8')
    bit_counts = {'0': 0, '1': 0}
    for byte in bytes_data:
        for i in range(8):
            bit = (byte >> i) & 1
            bit_counts[str(bit)] += 1
    total_bits = sum(bit_counts.values())
    if total_bits == 0:
        return 0, {}
    probs = {bit: count / total_bits for bit, count in bit_counts.items()}
    entropy = -sum(p * math.log2(p) for p in probs.values() if p > 0)
    return entropy, probs


def save_to_csv(counts, probs, filename='frequencies.csv', is_binary=False):
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Символ', 'Частота', 'Вероятность'] if not is_binary else ['Бит', 'Частота', 'Вероятность'])
        for key in sorted(counts):
            writer.writerow([key, counts[key], probs.get(key, 0)])


def binary_entropy_func(p):
    if p == 0 or p == 1:
        return 0
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def calculate_mutual_information(binary_entropy, p_error):
    if p_error == 0 or p_error == 1:
        return binary_entropy
    q = 0.5
    r = q * (1 - p_error) + (1 - q) * p_error
    if r == 0 or r == 1:
        return 0
    p_0_given_0 = (1 - p_error) * q / r
    p_0_given_1 = p_error * q / (1 - r)
    h_x_given_y_0 = binary_entropy_func(p_0_given_0)
    h_x_given_y_1 = binary_entropy_func(p_0_given_1)
    h_x_given_y = r * h_x_given_y_0 + (1 - r) * h_x_given_y_1
    mutual_info = binary_entropy - h_x_given_y
    return max(0, mutual_info)


def calculate_info_for_text(text, symbol_entropy, binary_entropy, alphabet, p_error=None):
    num_symbols = len([c for c in text.lower() if c in alphabet])

    bytes_data = text.encode('utf-8')
    n_bits = len(bytes_data) * 8
    
    symbol_info = num_symbols * symbol_entropy
    binary_info = n_bits * binary_entropy

    info_with_error = None
    if p_error is not None and binary_entropy is not None:
        mutual_info = calculate_mutual_information(binary_entropy, p_error)
        info_with_error = n_bits * mutual_info

    return symbol_info, binary_info, num_symbols, n_bits, info_with_error


class EntropyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Расчет энтропии и информации")

        self.file_path = tk.StringVar()
        self.use_file = tk.BooleanVar(value=False)
        self.use_name = tk.BooleanVar(value=True)
        self.alphabet_type = tk.StringVar(value="cyrillic")
        self.calculate_binary = tk.BooleanVar(value=False)
        self.calculate_error = tk.BooleanVar(value=False)
        self.error_prob = tk.StringVar(value="0.1")
        self.name = tk.StringVar(value="")

        self.file_check = tk.Checkbutton(root, text="Использовать файл:", variable=self.use_file,
                                         command=self.toggle_source)
        self.file_check.grid(row=0, column=0, sticky="w")
        self.file_entry = tk.Entry(root, textvariable=self.file_path, width=50, state='disabled')
        self.file_entry.grid(row=0, column=1)
        self.file_button = tk.Button(root, text="Выбрать файл", command=self.browse_file, state='disabled')
        self.file_button.grid(row=0, column=2)
        self.name_check = tk.Checkbutton(root, text="Использовать ФИО:", variable=self.use_name, command=self.toggle_source)
        self.name_check.grid(row=1, column=0, sticky="w")
        self.name_entry = tk.Entry(root, textvariable=self.name, width=50)
        self.name_entry.grid(row=1, column=1, columnspan=2)

        tk.Label(root, text="Тип алфавита:").grid(row=2, column=0, sticky="w")
        tk.Radiobutton(root, text="Latin", variable=self.alphabet_type, value="latin").grid(row=2, column=1, sticky="w")
        tk.Radiobutton(root, text="Cyrillic", variable=self.alphabet_type, value="cyrillic").grid(row=2, column=2, sticky="w")

        tk.Checkbutton(root, text="Рассчитать бинарную энтропию (пункт б)", variable=self.calculate_binary).grid(row=3, column=0, columnspan=3, sticky="w")

        tk.Checkbutton(root, text="Рассчитать с вероятностью ошибки (пункт г)", variable=self.calculate_error).grid(
            row=4, column=0, columnspan=3, sticky="w")
        tk.Label(root, text="Вероятность ошибки:").grid(row=5, column=0, sticky="w")
        tk.Entry(root, textvariable=self.error_prob, width=10).grid(row=5, column=1, sticky="w")

        tk.Button(root, text="Рассчитать", command=self.calculate).grid(row=6, column=0, columnspan=3)

        self.output = scrolledtext.ScrolledText(root, width=80, height=20)
        self.output.grid(row=7, column=0, columnspan=3)

        tk.Button(root, text="Показать гистограмму символов", command=self.plot_symbol_hist).grid(row=8, column=0)
        tk.Button(root, text="Показать гистограмму битов", command=self.plot_binary_hist).grid(row=8, column=1)

        self.symbol_probs = None
        self.binary_probs = None
        self.alphabet = None
        self.text = None
        self.symbol_entropy = None
        self.binary_entropy = None

    def toggle_source(self):
        if self.use_file.get() and self.use_name.get():
            if self.use_file.get():
                self.use_name.set(False)
            else:
                self.use_file.set(False)

        self.file_entry['state'] = 'normal' if self.use_file.get() else 'disabled'
        self.file_button['state'] = 'normal' if self.use_file.get() else 'disabled'
        self.name_entry['state'] = 'normal' if self.use_name.get() else 'disabled'

        if not self.use_file.get() and not self.use_name.get():
            self.use_name.set(True)

    def browse_file(self):
        file = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file:
            self.file_path.set(file)

    def calculate(self):
        if not (self.use_file.get() or self.use_name.get()):
            messagebox.showerror("Ошибка", "Выберите источник данных (файл или ФИО)")
            return

        if self.use_file.get():
            file_path = self.file_path.get().strip()
            if not file_path:
                messagebox.showerror("Ошибка", "Выберите файл")
                return
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    self.text = file.read()
                source_name = f"файла '{file_path}'"
                analysis_text = self.text[:50] + "..." if len(self.text) > 50 else self.text
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть файл: {e}")
                return
        else:  # Используем ФИО
            self.text = self.name.get().strip()
            if not self.text:
                messagebox.showerror("Ошибка", "Введите ФИО для расчета")
                return
            source_name = "ФИО"
            analysis_text = self.text

        alphabet_type = self.alphabet_type.get()
        if alphabet_type == 'latin':
            self.alphabet = LATIN_ALPHABET
        elif alphabet_type == 'cyrillic':
            self.alphabet = CYRILLIC_ALPHABET

        # Расчет энтропии символов
        self.symbol_entropy, self.symbol_probs, symbol_counts = calculate_entropy_and_probs(self.text, self.alphabet)

        output = f"Энтропия алфавита (на основе {source_name}): {self.symbol_entropy:.4f} бит/символ\n"
        output += "Частоты символов:\n"
        for char in sorted(symbol_counts):
            output += f"'{char}': {symbol_counts[char]} (вероятность: {self.symbol_probs.get(char, 0):.4f})\n"

        save_to_csv(symbol_counts, self.symbol_probs)
        output += "\nЧастоты символов сохранены в 'frequencies.csv'.\n"

        # Расчет бинарной энтропии
        calculate_binary = self.calculate_binary.get()
        self.binary_entropy = None
        self.binary_probs = None
        if calculate_binary:
            self.binary_entropy, self.binary_probs = calculate_binary_entropy(self.text)
            output += f"\nЭнтропия бинарного алфавита: {self.binary_entropy:.4f} бит/бит\n"
            output += "Частоты битов:\n"
            total_bits = len(self.text.encode('utf-8')) * 8
            for bit in sorted(self.binary_probs):
                output += f"{bit}: {self.binary_probs[bit] * total_bits:.0f} (вероятность: {self.binary_probs.get(bit, 0):.4f})\n"

            save_to_csv(self.binary_probs, self.binary_probs, filename='binary_frequencies.csv', is_binary=True)
            output += "Частоты битов сохранены в 'binary_frequencies.csv'.\n"

        # Расчет вероятности ошибки
        p_error = None
        if self.calculate_error.get():
            try:
                p_error = float(self.error_prob.get())
                if not 0 <= p_error <= 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Вероятность ошибки должна быть числом от 0 до 1.")
                return

        # Расчет информации для текста
        symbol_info, binary_info, num_symbols, n_bits, info_with_error = calculate_info_for_text(
            self.text, self.symbol_entropy,
            self.binary_entropy if (calculate_binary or p_error is not None) else 0, 
            self.alphabet, p_error
        )

        output += f"\nАнализ информации для текста: {analysis_text}\n"
        output += f"Общая длина текста: {len(self.text)} символов\n"
        output += f"Количество символов (из алфавита): {num_symbols}\n"
        output += f"Количество информации (символы, пункт (а)): {symbol_info:.4f} бит\n"
        if calculate_binary:
            output += f"Количество информации (бинарный код, пункт (б)): {binary_info:.4f} бит\n"
        if p_error is not None:
            output += f"Количество информации с вероятностью ошибки {p_error} (пункт г): {info_with_error:.4f} бит\n"

        output += "\nОбъяснение результатов:\n"
        output += "1. Символьная информация отражает теоретическую энтропию сообщения на основе распределения символов алфавита. Она показывает минимальное количество битов, необходимое для кодирования без потерь.\n"
        if calculate_binary:
            output += "2. Бинарная информация учитывает фактическое количество битов в UTF-8 кодировке и их энтропию. Она выше, так как включает избыточность кодировки (например, для кириллицы — 2 байта на символ).\n"
        if p_error is not None:
            output += f"3. С вероятностью ошибки {p_error}, информация уменьшается из-за шума в канале (mutual information). При p=0.5 канал полностью шумный, информация=0. При p=1.0 — детерминирован (инверсия), информация полная.\n"

        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, output)

    def plot_symbol_hist(self):
        if self.symbol_probs is None:
            messagebox.showerror("Ошибка", "Сначала выполните расчет")
            return
        chars = sorted(self.symbol_probs.keys())
        values = [self.symbol_probs[c] for c in chars]
        plt.bar(chars, values)
        plt.title("Вероятности символов")
        plt.xlabel("Символы")
        plt.ylabel("Вероятность")
        plt.show()

    def plot_binary_hist(self):
        if self.binary_probs is None:
            messagebox.showerror("Ошибка", "Сначала выполните расчет бинарной энтропии")
            return
        chars = sorted(self.binary_probs.keys())
        values = [self.binary_probs[c] for c in chars]
        plt.bar(chars, values)
        plt.title("Вероятности битов")
        plt.xlabel("Биты")
        plt.ylabel("Вероятность")
        plt.show()


if __name__ == "__main__":
    root = tk.Tk()
    app = EntropyApp(root)
    root.mainloop()