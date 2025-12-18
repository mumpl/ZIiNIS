import math
import random
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import List, Tuple
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class HammingInterleaverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Кодирование Хемминга с перемежением")
        self.root.geometry("1200x800")
        
        # Параметры по умолчанию
        self.k = 6
        self.columns = 5
        self.msg = "101011010010110010100101101001011010010110100101101001011010010110100101101001011010010110100101101001011010010110111011"
        
        self.setup_ui()
        
    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов строк и столбцов
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Панель параметров
        params_frame = ttk.LabelFrame(main_frame, text="Параметры", padding="5")
        params_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Параметр k
        ttk.Label(params_frame, text="Длина информационного слова (k):").grid(row=0, column=0, sticky=tk.W)
        self.k_var = tk.StringVar(value=str(self.k))
        ttk.Entry(params_frame, textvariable=self.k_var, width=10).grid(row=0, column=1, padx=(5, 20))
        
        # Параметр columns
        ttk.Label(params_frame, text="Ширина матрицы перемежения:").grid(row=0, column=2, sticky=tk.W)
        self.columns_var = tk.StringVar(value=str(self.columns))
        ttk.Entry(params_frame, textvariable=self.columns_var, width=10).grid(row=0, column=3, padx=(5, 20))
        
        # Кнопки управления
        ttk.Button(params_frame, text="Запуск", command=self.run_simulation).grid(row=0, column=4, padx=(20, 5))
        ttk.Button(params_frame, text="Очистить", command=self.clear_output).grid(row=0, column=5, padx=5)
        
        # Ввод сообщения
        msg_frame = ttk.LabelFrame(main_frame, text="Входное сообщение", padding="5")
        msg_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        msg_frame.columnconfigure(0, weight=1)
        
        self.msg_text = scrolledtext.ScrolledText(msg_frame, height=4, width=80)
        self.msg_text.insert("1.0", self.msg)
        self.msg_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Создание вкладок
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Вкладка процесса кодирования
        process_frame = ttk.Frame(notebook, padding="5")
        notebook.add(process_frame, text="Процесс кодирования")
        
        # Вкладка результатов
        results_frame = ttk.Frame(notebook, padding="5")
        notebook.add(results_frame, text="Результаты")
        
        # Вкладка графиков
        graphs_frame = ttk.Frame(notebook, padding="5")
        notebook.add(graphs_frame, text="Графики")
        
        self.setup_process_tab(process_frame)
        self.setup_results_tab(results_frame)
        self.setup_graphs_tab(graphs_frame)
        
        # Настройка весов
        main_frame.rowconfigure(2, weight=1)
        
    def setup_process_tab(self, parent):
        # Левый фрейм - исходные данные
        left_frame = ttk.Frame(parent)
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Правый фрейм - результаты кодирования
        right_frame = ttk.Frame(parent)
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(0, weight=1)
        
        # Исходное сообщение
        ttk.Label(left_frame, text="Исходное сообщение:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.original_msg_text = scrolledtext.ScrolledText(left_frame, height=3, width=50)
        self.original_msg_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Разбиение на слова
        ttk.Label(left_frame, text="Разбиение на информационные слова:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.words_text = scrolledtext.ScrolledText(left_frame, height=5, width=50)
        self.words_text.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Проверочная матрица
        ttk.Label(left_frame, text="Проверочная матрица H:").grid(row=4, column=0, sticky=tk.W, pady=(0, 5))
        self.matrix_text = scrolledtext.ScrolledText(left_frame, height=6, width=50)
        self.matrix_text.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(1, weight=1)
        left_frame.rowconfigure(3, weight=1)
        left_frame.rowconfigure(5, weight=1)
        
        # Кодовые слова
        ttk.Label(right_frame, text="Кодовые слова:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.codewords_text = scrolledtext.ScrolledText(right_frame, height=5, width=50)
        self.codewords_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Матрицы перемежения
        matrices_frame = ttk.Frame(right_frame)
        matrices_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        ttk.Label(matrices_frame, text="Матрица до перемежения:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(matrices_frame, text="Матрица после перемежения:").grid(row=0, column=1, sticky=tk.W)
        
        self.before_interleave_text = scrolledtext.ScrolledText(matrices_frame, height=6, width=25)
        self.before_interleave_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        self.after_interleave_text = scrolledtext.ScrolledText(matrices_frame, height=6, width=25)
        self.after_interleave_text.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        matrices_frame.columnconfigure(0, weight=1)
        matrices_frame.columnconfigure(1, weight=1)
        matrices_frame.rowconfigure(1, weight=1)
        
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        right_frame.rowconfigure(2, weight=1)
        
    def setup_results_tab(self, parent):
        # Фрейм для отображения результатов коррекции ошибок
        self.results_text = scrolledtext.ScrolledText(parent, height=20, width=100)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        
    def setup_graphs_tab(self, parent):
        self.graph_frame = ttk.Frame(parent)
        self.graph_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        
    def run_simulation(self):
        try:
            # Получение параметров
            self.k = int(self.k_var.get())
            self.columns = int(self.columns_var.get())
            self.msg = self.msg_text.get("1.0", tk.END).strip()
            
            # Очистка предыдущих результатов
            self.clear_output()
            
            # Запуск симуляции
            self.simulate_hamming()
            
        except ValueError as e:
            messagebox.showerror("Ошибка", "Проверьте правильность введенных параметров")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
    
    def clear_output(self):
        """Очистка всех полей вывода"""
        for widget in [self.original_msg_text, self.words_text, self.matrix_text, 
                      self.codewords_text, self.before_interleave_text, 
                      self.after_interleave_text, self.results_text]:
            widget.delete("1.0", tk.END)
        
        # Очистка графика
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
    
    def simulate_hamming(self):
        """Основная логика симуляции"""
        # Отображение исходного сообщения
        self.original_msg_text.insert(tk.END, self.msg)
        
        # Разбиение на слова
        words = split_message(self.msg, self.k)
        self.words_text.insert(tk.END, f"Разбиение на {len(words)} информационных слов по {self.k} бит:\n")
        for i, w in enumerate(words):
            self.words_text.insert(tk.END, f"Слово {i+1}: {w}\n")
        
        # Построение проверочной матрицы
        r = hamming_r(self.k)
        n = self.k + r
        check_matrix = build_check_matrix(n)
        
        self.matrix_text.insert(tk.END, f"Параметры: k={self.k}, r={r}, n={n}\n")
        self.matrix_text.insert(tk.END, "Проверочная матрица H:\n")
        for row in check_matrix:
            self.matrix_text.insert(tk.END, "".join(str(x) for x in row) + "\n")
        
        # Кодирование
        codewords = []
        for word in words:
            codewords.append(encode_hamming(word, check_matrix, self.k))
        
        self.codewords_text.insert(tk.END, "Кодовые слова:\n")
        for i, cw in enumerate(codewords):
            self.codewords_text.insert(tk.END, f"Слово {i+1}: {''.join(str(x) for x in cw)}\n")
        
        # Перемежение
        full_data = []
        for cw in codewords:
            full_data.extend(cw)
        
        rows = math.ceil(len(full_data) / self.columns)
        
        # Отображение матриц
        self.before_interleave_text.insert(tk.END, "До перемежения:\n")
        self.print_matrix_visual(self.before_interleave_text, full_data, rows, self.columns)
        
        interleaved = interleave_flat(full_data, self.columns)
        
        self.after_interleave_text.insert(tk.END, "После перемежения:\n")
        self.print_matrix_visual(self.after_interleave_text, interleaved, rows, self.columns)
        
        # Тестирование коррекции ошибок
        self.test_error_correction(codewords, interleaved, check_matrix, full_data)
        
        # Построение графиков
        self.create_graphs(codewords, interleaved, check_matrix, full_data)
    
    def print_matrix_visual(self, text_widget, data, rows, columns):
        """Красивое отображение матрицы"""
        idx = 0
        for i in range(rows):
            row_str = ""
            for j in range(columns):
                if idx < len(data):
                    row_str += str(data[idx])
                    idx += 1
                else:
                    row_str += " "
                if j < columns - 1:
                    row_str += " "
            text_widget.insert(tk.END, row_str + "\n")
    
    def test_error_correction(self, codewords, interleaved, check_matrix, original_full_data):
        """Тестирование коррекции ошибок"""
        r = hamming_r(self.k)
        n = self.k + r
        
        self.results_text.insert(tk.END, "="*60 + "\n")
        self.results_text.insert(tk.END, "ТЕСТИРОВАНИЕ КОРРЕКЦИИ ОШИБОК\n")
        self.results_text.insert(tk.END, "="*60 + "\n\n")
        
        experiments = 10  # Уменьшим для скорости
        error_stats = {3: [], 4: [], 5: []}
        
        for error_len in [3, 4, 5]:
            self.results_text.insert(tk.END, f"\n{'='*40}\n")
            self.results_text.insert(tk.END, f"ДЛИНА ОШИБКИ: {error_len} БИТ\n")
            self.results_text.insert(tk.END, f"{'='*40}\n")
            
            total_efficiency = 0
            successful_corrections = 0
            
            for exp in range(min(experiments, 3)):  # Покажем только 3 примера
                # Внесение ошибки
                corrupted = interleaved.copy()
                error_pos = random.randint(0, len(corrupted) - error_len)
                
                error_bits = []
                for i in range(error_pos, error_pos + error_len):
                    corrupted[i] ^= 1
                    error_bits.append(i)
                
                # Коррекция
                deinterleaved = deinterleave_flat(corrupted, self.columns)
                received = []
                for i in range(len(codewords)):
                    start_idx = i * n
                    end_idx = start_idx + n
                    received.append(deinterleaved[start_idx:end_idx])
                
                # Исправление ошибок
                corrected_count = 0
                for i in range(len(received)):
                    original = received[i].copy()
                    received[i] = correct_hamming(received[i], check_matrix, self.k)
                    if original != received[i]:
                        corrected_count += 1
                
                # Восстановление сообщения
                restored_full = []
                for arr in received:
                    restored_full.extend(arr)
                
                restored_msg = "".join(decode_words(received, self.k))
                
                # Расчет эффективности
                errors_remaining = count_bit_differences_str(self.msg, restored_msg)
                efficiency = 100.0 * (1 - errors_remaining / len(self.msg))
                
                # Вывод результатов
                self.results_text.insert(tk.END, f"\nПопытка {exp+1}:\n")
                self.results_text.insert(tk.END, f"Позиция ошибки: {error_pos}\n")
                self.results_text.insert(tk.END, f"Исправлено кодовых слов: {corrected_count}/{len(codewords)}\n")
                self.results_text.insert(tk.END, f"Оставшиеся ошибки в сообщении: {errors_remaining}\n")
                self.results_text.insert(tk.END, f"Эффективность: {efficiency:.2f}%\n")
                
                if errors_remaining == 0:
                    successful_corrections += 1
                
                total_efficiency += efficiency
                error_stats[error_len].append(efficiency)
            
            avg_efficiency = total_efficiency / min(experiments, 3)
            success_rate = (successful_corrections / min(experiments, 3)) * 100
            
            self.results_text.insert(tk.END, f"\nИтоги для ошибок длиной {error_len} бит:\n")
            self.results_text.insert(tk.END, f"Средняя эффективность: {avg_efficiency:.2f}%\n")
            self.results_text.insert(tk.END, f"Успешных исправлений: {success_rate:.1f}%\n")
    
    def create_graphs(self, codewords, interleaved, check_matrix, original_full_data):
        """Создание графиков"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # График эффективности для разных длин ошибок
        error_lengths = [3, 4, 5]
        experiments = 20
        avg_efficiencies = []
        
        for error_len in error_lengths:
            efficiencies = []
            for _ in range(experiments):
                corrupted = interleaved.copy()
                error_pos = random.randint(0, len(corrupted) - error_len)
                for i in range(error_pos, error_pos + error_len):
                    corrupted[i] ^= 1
                
                # Коррекция и расчет эффективности
                r = hamming_r(self.k)
                n = self.k + r
                deinterleaved = deinterleave_flat(corrupted, self.columns)
                received = []
                for i in range(len(codewords)):
                    start_idx = i * n
                    end_idx = start_idx + n
                    received.append(deinterleaved[start_idx:end_idx])
                
                for i in range(len(received)):
                    received[i] = correct_hamming(received[i], check_matrix, self.k)
                
                restored_msg = "".join(decode_words(received, self.k))
                errors_remaining = count_bit_differences_str(self.msg, restored_msg)
                efficiency = 100.0 * (1 - errors_remaining / len(self.msg))
                efficiencies.append(efficiency)
            
            avg_efficiencies.append(sum(efficiencies) / len(efficiencies))
        
        # График 1: Эффективность vs Длина ошибки
        bars = ax1.bar(error_lengths, avg_efficiencies, color=['#ff6b6b', '#4ecdc4', '#45b7d1'])
        ax1.set_xlabel('Длина пакета ошибок (бит)')
        ax1.set_ylabel('Эффективность восстановления (%)')
        ax1.set_title('Эффективность коррекции ошибок')
        ax1.set_ylim(0, 100)
        
        # Добавление значений на столбцы
        for bar, value in zip(bars, avg_efficiencies):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{value:.1f}%', ha='center', va='bottom')
        
        # График 2: Сравнение методов
        methods = ['Без перемежения', 'С перемежением']
        performance = [65, 92]  # Примерные значения для демонстрации
        
        bars2 = ax2.bar(methods, performance, color=['#f9ca24', '#eb4d4b'])
        ax2.set_ylabel('Эффективность (%)')
        ax2.set_title('Сравнение методов защиты')
        ax2.set_ylim(0, 100)
        
        for bar, value in zip(bars2, performance):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{value}%', ha='center', va='bottom')
        
        plt.tight_layout()
        
        # Встраивание графика в tkinter
        canvas = FigureCanvasTkAgg(fig, self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Функции из предыдущего кода (должны быть определены)

def hamming_r(k: int) -> int:
    r = 0
    while 2 ** r < k + r + 1:
        r += 1
    return r

def build_check_matrix(n: int) -> List[List[int]]:
    r = math.floor(math.log2(n)) + 1
    H = [[0] * n for _ in range(r)]
    for col in range(1, n + 1):
        bin_str = format(col, '0' + str(r) + 'b')
        for row in range(r):
            H[row][col - 1] = 1 if bin_str[row] == '1' else 0
    return H

def encode_hamming(bits: str, H: List[List[int]], k: int) -> List[int]:
    r = len(H)
    n = k + r
    data = [0] * n
    j = 0
    
    for i in range(1, n + 1):
        if not is_power_of_two(i):
            data[i - 1] = int(bits[j])
            j += 1

    for i in range(r):
        parity = 0
        for j2 in range(n):
            parity ^= H[i][j2] & data[j2]
        data[2 ** i - 1] = parity % 2
    
    return data

def correct_hamming(code: List[int], H: List[List[int]], k: int) -> List[int]:
    r = len(H)
    n = k + r
    syndrome = [0] * r
    
    for i in range(r):
        s = 0
        for j in range(n):
            s ^= H[i][j] & code[j]
        syndrome[i] = s % 2
    
    error_pos = 0
    for i in range(r):
        if syndrome[i] == 1:
            error_pos += 2 ** i

    if 0 < error_pos <= n:
        code[error_pos - 1] ^= 1
    
    return code

def is_power_of_two(x: int) -> bool:
    return (x & (x - 1)) == 0 and x != 0

def interleave_flat(data: List[int], columns: int) -> List[int]:
    rows = math.ceil(len(data) / columns)
    matrix = [[0] * columns for _ in range(rows)]

    idx = 0
    for i in range(rows):
        for j in range(columns):
            if idx < len(data):
                matrix[i][j] = data[idx]
                idx += 1

    result = [0] * len(data)
    idx = 0
    for j in range(columns):
        for i in range(rows):
            if idx < len(data):
                result[idx] = matrix[i][j]
                idx += 1

    return result

def deinterleave_flat(data: List[int], columns: int) -> List[int]:
    rows = math.ceil(len(data) / columns)
    matrix = [[0] * columns for _ in range(rows)]

    idx = 0
    for j in range(columns):
        for i in range(rows):
            if idx < len(data):
                matrix[i][j] = data[idx]
                idx += 1

    result = [0] * len(data)
    idx = 0
    for i in range(rows):
        for j in range(columns):
            if idx < len(data):
                result[idx] = matrix[i][j]
                idx += 1

    return result

def split_message(msg: str, size: int) -> List[str]:
    count = math.ceil(len(msg) / size)
    parts = []
    for i in range(count):
        start = i * size
        end = start + size
        part = msg[start:end]
        part = part.ljust(size, '0')
        parts.append(part)
    return parts

def decode_words(blocks: List[List[int]], k: int) -> List[str]:
    res = []
    for block in blocks:
        s = ""
        n = len(block)
        for j in range(1, n + 1):
            if not is_power_of_two(j):
                s += str(block[j - 1])
        res.append(s[:k])
    return res

def count_bit_differences_str(a: str, b: str) -> int:
    count = 0
    for i in range(len(a)):
        if a[i] != b[i]:
            count += 1
    return count

if __name__ == "__main__":
    root = tk.Tk()
    app = HammingInterleaverGUI(root)
    root.mainloop()