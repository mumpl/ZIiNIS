import math
import random
import tkinter as tk
from tkinter import scrolledtext, messagebox
from typing import List

class SimpleHammingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Перемежение и деперемежение")
        self.root.geometry("1000x700")
        
        # Параметры по умолчанию
        self.k = 6
        self.columns = 5
        self.msg = "101011010010110010100101101001011010010110100101101001011010010110100101101001011010010110100101101001011010010110111011"
        
        self.create_widgets()
        
    def create_widgets(self):
        # Верхняя панель с параметрами
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=5)
        
        tk.Label(top_frame, text="k:").grid(row=0, column=0, padx=2)
        self.k_entry = tk.Entry(top_frame, width=5)
        self.k_entry.insert(0, str(self.k))
        self.k_entry.grid(row=0, column=1, padx=2)
        
        tk.Label(top_frame, text="Столбцы:").grid(row=0, column=2, padx=2)
        self.columns_entry = tk.Entry(top_frame, width=5)
        self.columns_entry.insert(0, str(self.columns))
        self.columns_entry.grid(row=0, column=3, padx=2)
        
        tk.Button(top_frame, text="Запуск", command=self.run).grid(row=0, column=4, padx=5)
        tk.Button(top_frame, text="Очистить", command=self.clear).grid(row=0, column=5, padx=2)
        
        # Поле для ввода сообщения
        msg_frame = tk.Frame(self.root)
        msg_frame.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(msg_frame, text="Сообщение:").pack(anchor=tk.W)
        self.msg_text = scrolledtext.ScrolledText(msg_frame, height=3, width=100)
        self.msg_text.insert("1.0", self.msg)
        self.msg_text.pack(fill=tk.X)
        
        # Область вывода результатов
        output_frame = tk.Frame(self.root)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, width=100, height=30)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
    def clear(self):
        self.output_text.delete("1.0", tk.END)
    
    def run(self):
        try:
            self.k = int(self.k_entry.get())
            self.columns = int(self.columns_entry.get())
            self.msg = self.msg_text.get("1.0", tk.END).strip()
            
            self.clear()
            self.simulate()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте параметры")
    
    def simulate(self):
        output = self.output_text
        
        # Вывод исходных данных
        output.insert(tk.END, "Исходное сообщение:\n")
        output.insert(tk.END, f"{self.msg}\n\n")
        
        # Разбиение на слова
        words = split_message(self.msg, self.k)
        output.insert(tk.END, f"Разбиение на {len(words)} слов по {self.k} бит:\n")
        for i, w in enumerate(words):
            output.insert(tk.END, f"Слово {i+1}: {w}\n")
        output.insert(tk.END, "\n")
        
        # Построение проверочной матрицы
        r = hamming_r(self.k)
        n = self.k + r
        check_matrix = build_check_matrix(n)
        
        output.insert(tk.END, "Параметры кода Хемминга:\n")
        output.insert(tk.END, f"k = {self.k}, r = {r}, n = {n}\n\n")
        
        output.insert(tk.END, "Проверочная матрица  H:\n")
        for row in check_matrix:
            output.insert(tk.END, "".join(str(x) for x in row) + "\n")
        output.insert(tk.END, "\n")
        
        # Кодирование
        codewords = []
        for word in words:
            codewords.append(encode_hamming(word, check_matrix, self.k))
        
        output.insert(tk.END, "Кодовые слова:\n")
        for i, cw in enumerate(codewords):
            output.insert(tk.END, f"Слово {i+1}: {''.join(str(x) for x in cw)}\n")
        output.insert(tk.END, "\n")
        
        # Перемежение
        full_data = []
        for cw in codewords:
            full_data.extend(cw)
        
        rows = math.ceil(len(full_data) / self.columns)
        
        output.insert(tk.END, "--- Перемежение ---\n")
        
        output.insert(tk.END, "Матрица до перемежения:\n")
        self.print_matrix(output, full_data, rows, self.columns)
        output.insert(tk.END, "\n")
        
        interleaved = interleave_flat(full_data, self.columns)
        
        output.insert(tk.END, "Матрица после перемежения:\n")
        self.print_matrix(output, interleaved, rows, self.columns)
        output.insert(tk.END, "\n")
        
        output.insert(tk.END, "Строка после перемежения:\n")
        output.insert(tk.END, "".join(str(x) for x in interleaved) + "\n\n")
        
        # Тестирование коррекции ошибок
        self.test_errors(codewords, interleaved, check_matrix, full_data)
        
        output.see(tk.END)
    
    def print_matrix(self, output, data, rows, columns):
        """Вывод матрицы"""
        idx = 0
        for i in range(rows):
            for j in range(columns):
                if idx < len(data):
                    output.insert(tk.END, str(data[idx]))
                    idx += 1
                else:
                    output.insert(tk.END, " ")
            output.insert(tk.END, "\n")
    
    def test_errors(self, codewords, interleaved, check_matrix, original_full_data):
        """Тестирование коррекции ошибок"""
        output = self.output_text
        r = hamming_r(self.k)
        n = self.k + r
        
        output.insert(tk.END, "Тестирование коррекции ошибок\n")
        
        for error_len in [3, 4, 5]:
            output.insert(tk.END, f" Длина ошибки: {error_len} бит \n")
            
            # Внесение ошибки
            corrupted = interleaved.copy()
            error_pos = random.randint(0, len(corrupted) - error_len)
            
            for i in range(error_pos, error_pos + error_len):
                corrupted[i] ^= 1
            
            output.insert(tk.END, f"Ошибка с позиции {error_pos}, длина = {error_len}\n")
            output.insert(tk.END, f"Строка с ошибками: {''.join(str(x) for x in corrupted)}\n")
            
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
                original_word = received[i].copy()
                received[i] = correct_hamming(received[i], check_matrix, self.k)
                if original_word != received[i]:
                    corrected_count += 1
            
            # Восстановление сообщения
            restored_msg = "".join(decode_words(received, self.k))
            
            # Расчет эффективности
            errors_remaining = count_bit_differences_str(self.msg, restored_msg)
            efficiency = 100.0 * (1 - errors_remaining / len(self.msg))
            
            # output.insert(tk.END, f"Исправлено кодовых слов: {corrected_count}/{len(codewords)}\n")
            # output.insert(tk.END, f"Оставшиеся ошибки: {errors_remaining}\n")
            output.insert(tk.END, f"Эффективность: {efficiency:.2f}%\n")
            output.insert(tk.END, f"Исправленное сообщение: {restored_msg}\n\n")
        
        # Статистика по группам ошибок
        output.insert(tk.END, "Статистика (35 экспериментов для каждой длины ошибки):\n")
        
        experiments = 35
        total_overall_diff = 0
        total_overall_runs = 0
        
        for error_len in [3, 4, 5]:
            total_diff = 0
            
            for exp in range(experiments):
                corrupted = interleaved.copy()
                error_pos = random.randint(0, len(corrupted) - error_len)
                
                for i in range(error_pos, error_pos + error_len):
                    corrupted[i] ^= 1
                
                deinterleaved = deinterleave_flat(corrupted, self.columns)
                received = []
                for i in range(len(codewords)):
                    start_idx = i * n
                    end_idx = start_idx + n
                    received.append(deinterleaved[start_idx:end_idx])
                
                for i in range(len(received)):
                    received[i] = correct_hamming(received[i], check_matrix, self.k)
                
                restored_msg = "".join(decode_words(received, self.k))
                diff = count_bit_differences_str(self.msg, restored_msg)
                total_diff += diff
            
            percent_errors = 100.0 * ((total_diff / experiments) / len(self.msg))
            output.insert(tk.END, f"Длина ошибки {error_len} бит: {percent_errors:.2f}% неисправленных ошибок\n")
            
            total_overall_diff += total_diff
            total_overall_runs += experiments
        
        avg_all = total_overall_diff / total_overall_runs
        interleaving_efficiency = 100.0 * (1 - avg_all / len(self.msg))
        output.insert(tk.END, f"\nЭффективность перемежения: {interleaving_efficiency:.2f}%\n")

# Функции кодирования Хемминга (остаются без изменений)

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
    app = SimpleHammingGUI(root)
    root.mainloop()