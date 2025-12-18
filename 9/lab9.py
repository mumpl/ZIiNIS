import math
import tkinter as tk
from tkinter import ttk, scrolledtext
from collections import defaultdict
from typing import Dict, List

mantis = 4

def build_dynamic_table(text: str) -> Dict[str, float]:
    """Таблица динамических вероятностей из самого сообщения"""
    freq = defaultdict(int)
    
    for char in text:
        freq[char] += 1
    
    total = len(text)
    # Преобразуем частоты в вероятности с округлением
    table = {char: round(count / total, mantis) for char, count in freq.items()}
    
    # Сортируем по убыванию вероятности
    return dict(sorted(table.items(), key=lambda x: x[1], reverse=True))

# Метод Шеннона-Фано
def shannon_fano(table: Dict[str, float]) -> Dict[str, str]:
    """Кодирование методом Шеннона-Фано"""
    items = list(table.items())
    codes = {char: "" for char in table.keys()}
    
    def shannon_split(start: int, end: int):
        if end - start <= 1:
            return
        
        total = sum(items[i][1] for i in range(start, end))
        partial = 0
        split = start
        
        for i in range(start, end):
            partial += items[i][1]
            if partial >= total / 2:
                split = i + 1
                break
        
        for i in range(start, split):
            char = items[i][0]
            codes[char] += "1"
        
        for i in range(split, end):
            char = items[i][0]
            codes[char] += "0"
        
        shannon_split(start, split)
        shannon_split(split, end)
    
    shannon_split(0, len(items))
    return codes

# Метод Хаффмана
class Node:
    """Узел дерева Хаффмана"""
    def __init__(self, symbol: str = "", probability: float = 0):
        self.symbol = symbol
        self.probability = probability
        self.left = None
        self.right = None
    
    def __lt__(self, other):
        return self.probability < other.probability

def huffman(table: Dict[str, float]) -> Dict[str, str]:
    """Кодирование методом Хаффмана"""
    nodes = [Node(char, prob) for char, prob in table.items()]
    
    while len(nodes) > 1:
        nodes.sort(key=lambda x: x.probability)
        left = nodes.pop(0)
        right = nodes.pop(0)
        parent = Node(left.symbol + right.symbol, left.probability + right.probability)
        parent.left = left
        parent.right = right
        nodes.append(parent)
    
    codes = {}
    
    def build_codes(node: Node, prefix: str = ""):
        if node.left is None and node.right is None:
            codes[node.symbol] = prefix
            return
        
        if node.left:
            build_codes(node.left, prefix + "0")
        if node.right:
            build_codes(node.right, prefix + "1")
    
    if nodes:
        build_codes(nodes[0])
    
    return codes

def encode(text: str, codes: Dict[str, str]) -> str:
    """Прямое кодирование текста"""
    return ''.join(codes[char] for char in text)

def decode(encoded: str, codes: Dict[str, str]) -> str:
    """Обратное декодирование"""
    reverse_codes = {code: char for char, code in codes.items()}
    result = []
    current = ""
    
    for bit in encoded:
        current += bit
        if current in reverse_codes:
            result.append(reverse_codes[current])
            current = ""
    
    return ''.join(result)

class EncodingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Кодирование сообщений")
        self.root.geometry("800x700")
        
        # Основной фрейм
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка расширения окна
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Кодирование сообщений методами Шеннона-Фано и Хаффмана", 
                               font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Поле для ввода текста
        ttk.Label(main_frame, text="Введите текст:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.text_entry = tk.Text(main_frame, height=3, width=50)
        self.text_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(0, 10))
        self.text_entry.insert("1.0", "АвчинникЕлизавета")
        
        # Кнопка для обработки
        self.process_button = ttk.Button(main_frame, text="Выполнить кодирование", command=self.process_text)
        self.process_button.grid(row=2, column=0, columnspan=2, pady=(0, 10))
        
        # Создаем Notebook (вкладки)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Настройка расширения для Notebook
        main_frame.rowconfigure(3, weight=1)
        
        # Создаем вкладки
        self.tab1 = ttk.Frame(self.notebook)
        self.tab2 = ttk.Frame(self.notebook)
        self.tab3 = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab1, text="Результаты")
        self.notebook.add(self.tab2, text="Вероятности")
        self.notebook.add(self.tab3, text="Эффективность")
        
        # Настройка расширения вкладок
        for tab in [self.tab1, self.tab2, self.tab3]:
            tab.columnconfigure(0, weight=1)
            tab.rowconfigure(1, weight=1)
        
        # Вкладка 1: Результаты
        self.setup_results_tab()
        
        # Вкладка 2: Вероятности
        self.setup_probabilities_tab()
        
        # Вкладка 3: Эффективность
        self.setup_efficiency_tab()
        
        # Информационная панель
        self.status_label = ttk.Label(main_frame, text="Готово к работе. Введите текст и нажмите 'Выполнить кодирование'")
        self.status_label.grid(row=4, column=0, columnspan=2, pady=(5, 0))
    
    def setup_results_tab(self):
        """Настройка вкладки с результатами"""
        # Исходный текст
        ttk.Label(self.tab1, text="Исходный текст:").grid(row=0, column=0, sticky=tk.W, pady=(5, 0))
        self.original_text = tk.StringVar()
        ttk.Label(self.tab1, textvariable=self.original_text, wraplength=600).grid(row=1, column=0, sticky=tk.W)
        
        # Коды Шеннона-Фано
        ttk.Label(self.tab1, text="Коды Шеннона-Фано:").grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        self.sf_text = scrolledtext.ScrolledText(self.tab1, height=5, width=70)
        self.sf_text.grid(row=3, column=0, sticky=(tk.W, tk.E), padx=5)
        
        # Коды Хаффмана
        ttk.Label(self.tab1, text="Коды Хаффмана:").grid(row=4, column=0, sticky=tk.W, pady=(10, 0))
        self.huff_text = scrolledtext.ScrolledText(self.tab1, height=5, width=70)
        self.huff_text.grid(row=5, column=0, sticky=(tk.W, tk.E), padx=5)
        
        # Закодированные сообщения
        ttk.Label(self.tab1, text="Закодированное сообщение (Шеннона-Фано):").grid(row=6, column=0, sticky=tk.W, pady=(10, 0))
        self.sf_encoded = tk.StringVar()
        ttk.Label(self.tab1, textvariable=self.sf_encoded, wraplength=600).grid(row=7, column=0, sticky=tk.W)
        
        ttk.Label(self.tab1, text="Закодированное сообщение (Хаффман):").grid(row=8, column=0, sticky=tk.W, pady=(10, 0))
        self.hf_encoded = tk.StringVar()
        ttk.Label(self.tab1, textvariable=self.hf_encoded, wraplength=600).grid(row=9, column=0, sticky=tk.W)
        
        # Декодированные сообщения
        ttk.Label(self.tab1, text="Декодированное сообщение (Шеннона-Фано):").grid(row=10, column=0, sticky=tk.W, pady=(10, 0))
        self.sf_decoded = tk.StringVar()
        ttk.Label(self.tab1, textvariable=self.sf_decoded, wraplength=600).grid(row=11, column=0, sticky=tk.W)
        
        ttk.Label(self.tab1, text="Декодированное сообщение (Хаффман):").grid(row=12, column=0, sticky=tk.W, pady=(10, 0))
        self.hf_decoded = tk.StringVar()
        ttk.Label(self.tab1, textvariable=self.hf_decoded, wraplength=600).grid(row=13, column=0, sticky=tk.W)
    
    def setup_probabilities_tab(self):
        """Настройка вкладки с вероятностями"""
        # Таблица вероятностей
        ttk.Label(self.tab2, text="Вероятности появления символов:").grid(row=0, column=0, sticky=tk.W, pady=(5, 0))
        self.probabilities_text = scrolledtext.ScrolledText(self.tab2, height=15, width=70)
        self.probabilities_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
    
    def setup_efficiency_tab(self):
        """Настройка вкладки с эффективностью"""
        # Показатели эффективности
        ttk.Label(self.tab3, text="Эффективность кодирования:", font=("Arial", 11, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(10, 5))
        
        # ASCII
        ttk.Label(self.tab3, text="Кодирование ASCII:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.ascii_info = tk.StringVar()
        ttk.Label(self.tab3, textvariable=self.ascii_info).grid(row=2, column=0, sticky=tk.W)
        
        # Шеннона-Фано
        ttk.Label(self.tab3, text="Метод Шеннона-Фано:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=(10, 0))
        self.sf_info = tk.StringVar()
        ttk.Label(self.tab3, textvariable=self.sf_info).grid(row=4, column=0, sticky=tk.W)
        
        # Хаффман
        ttk.Label(self.tab3, text="Метод Хаффмана:", font=("Arial", 10)).grid(row=5, column=0, sticky=tk.W, pady=(10, 0))
        self.huff_info = tk.StringVar()
        ttk.Label(self.tab3, textvariable=self.huff_info).grid(row=6, column=0, sticky=tk.W)
        
        # Сравнение
        ttk.Label(self.tab3, text="Сравнение эффективности:", font=("Arial", 11, "bold")).grid(row=7, column=0, sticky=tk.W, pady=(20, 5))
        self.comparison_text = scrolledtext.ScrolledText(self.tab3, height=5, width=70)
        self.comparison_text.grid(row=8, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
    
    def process_text(self):
        """Обработка текста и вывод результатов"""
        try:
            # Получаем текст
            text = self.text_entry.get("1.0", tk.END).strip()
            if not text:
                self.status_label.config(text="Ошибка: Введите текст для кодирования")
                return
            
            self.status_label.config(text="Выполняется кодирование...")
            self.root.update()
            
            # Обновляем исходный текст
            self.original_text.set(text)
            
            # Строим таблицу вероятностей
            dynamic_table = build_dynamic_table(text)
            
            # Обновляем вкладку вероятностей
            self.probabilities_text.delete("1.0", tk.END)
            for char, prob in dynamic_table.items():
                self.probabilities_text.insert(tk.END, f"{char} : {prob}\n")
            
            # Получаем коды
            sf_codes = shannon_fano(dynamic_table)
            huff_codes = huffman(dynamic_table)
            
            # Обновляем таблицы кодов
            self.sf_text.delete("1.0", tk.END)
            for char, code in sf_codes.items():
                self.sf_text.insert(tk.END, f"{char} : {code}\n")
            
            self.huff_text.delete("1.0", tk.END)
            for char, code in huff_codes.items():
                self.huff_text.insert(tk.END, f"{char} : {code}\n")
            
            # Кодируем текст
            sf_encoded = encode(text, sf_codes)
            hf_encoded = encode(text, huff_codes)
            
            self.sf_encoded.set(sf_encoded)
            self.hf_encoded.set(hf_encoded)
            
            # Декодируем
            sf_decoded = decode(sf_encoded, sf_codes)
            hf_decoded = decode(hf_encoded, huff_codes)
            
            self.sf_decoded.set(sf_decoded)
            self.hf_decoded.set(hf_decoded)
            
            # Рассчитываем эффективность
            ascii_bits = len(text) * 8
            sf_bits = len(sf_encoded)
            hf_bits = len(hf_encoded)
            
            sf_compression = ascii_bits / sf_bits if sf_bits > 0 else 0
            hf_compression = ascii_bits / hf_bits if hf_bits > 0 else 0
            
            # Обновляем вкладку эффективности
            self.ascii_info.set(f"Длина: {ascii_bits} бит")
            self.sf_info.set(f"Длина: {sf_bits} бит, Сжатие: {sf_compression:.2f} раз")
            self.huff_info.set(f"Длина: {hf_bits} бит, Сжатие: {hf_compression:.2f} раз")
            
            # Обновляем сравнение
            self.comparison_text.delete("1.0", tk.END)
            comparison = f"""
Метод                Длина (бит)   Сжатие (раз)
----------------------------------------------
ASCII                 {ascii_bits:<12} 1.00
Шеннона-Фано          {sf_bits:<12} {sf_compression:.2f}
Хаффман               {hf_bits:<12} {hf_compression:.2f}

Вывод: Метод {'Хаффмана' if hf_bits <= sf_bits else 'Шеннона-Фано'} обеспечивает {'лучшее' if hf_bits <= sf_bits else 'худшее'} сжатие для данного текста.
"""
            self.comparison_text.insert(tk.END, comparison)
            
            # Переключаемся на первую вкладку
            self.notebook.select(0)
            
            self.status_label.config(text="Кодирование успешно выполнено!")
            
        except Exception as e:
            self.status_label.config(text=f"Ошибка: {str(e)}")

def main():
    root = tk.Tk()
    app = EncodingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()