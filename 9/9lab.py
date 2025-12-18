import tkinter as tk
from tkinter import scrolledtext
from collections import defaultdict

class SimpleEncoderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Кодирование сообщений")
        self.root.geometry("800x600")
        
        # Настройка сетки для расширения
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=1)
        
        # Заголовок
        title_label = tk.Label(root, text="Кодирование методом Шеннона-Фано и Хаффмана", 
                              font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, pady=10)
        
        # Поле ввода
        input_frame = tk.Frame(root)
        input_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        input_frame.grid_columnconfigure(1, weight=1)
        
        tk.Label(input_frame, text="Текст:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        self.text_entry = tk.Entry(input_frame, width=50)
        self.text_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.text_entry.insert(0, "АвчинникЕлизавета")
        
        # Кнопка
        self.encode_button = tk.Button(input_frame, text="Закодировать", 
                                      command=self.encode_message, bg="#4CAF50", fg="white")
        self.encode_button.grid(row=0, column=2)
        
        # Область вывода результатов
        self.result_text = scrolledtext.ScrolledText(root, height=25, width=90, 
                                                    font=("Courier", 10))
        self.result_text.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
    
    def build_dynamic_table(self, text):
        """Таблица вероятностей символов"""
        freq = defaultdict(int)
        for char in text:
            freq[char] += 1
        
        total = len(text)
        table = {char: round(count/total, 4) for char, count in freq.items()}
        return dict(sorted(table.items(), key=lambda x: x[1], reverse=True))
    
    def shannon_fano(self, table):
        """Метод Шеннона-Фано"""
        items = list(table.items())
        codes = {char: "" for char in table.keys()}
        
        def split(start, end):
            if end - start <= 1:
                return
            
            total = sum(items[i][1] for i in range(start, end))
            partial = 0
            split_idx = start
            
            for i in range(start, end):
                partial += items[i][1]
                if partial >= total / 2:
                    split_idx = i + 1
                    break
            
            for i in range(start, split_idx):
                codes[items[i][0]] += "1"
            for i in range(split_idx, end):
                codes[items[i][0]] += "0"
            
            split(start, split_idx)
            split(split_idx, end)
        
        split(0, len(items))
        return codes
    
    def huffman(self, table):
        """Метод Хаффмана"""
        class Node:
            def __init__(self, symbol, prob):
                self.symbol = symbol
                self.prob = prob
                self.left = None
                self.right = None
        
        nodes = [Node(char, prob) for char, prob in table.items()]
        
        while len(nodes) > 1:
            nodes.sort(key=lambda x: x.prob)
            left = nodes.pop(0)
            right = nodes.pop(0)
            
            parent = Node(left.symbol + right.symbol, left.prob + right.prob)
            parent.left = left
            parent.right = right
            
            nodes.append(parent)
        
        codes = {}
        def build_codes(node, code=""):
            if node.left is None and node.right is None:
                codes[node.symbol] = code
                return
            build_codes(node.left, code + "0")
            build_codes(node.right, code + "1")
        
        if nodes:
            build_codes(nodes[0])
        return codes
    
    def encode(self, text, codes):
        """Кодирование текста"""
        return ''.join(codes[char] for char in text)
    
    def decode(self, encoded, codes):
        """Декодирование текста"""
        reverse = {code: char for char, code in codes.items()}
        result = ""
        current = ""
        
        for bit in encoded:
            current += bit
            if current in reverse:
                result += reverse[current]
                current = ""
        
        return result
    
    def encode_message(self):
        """Основная функция обработки"""
        text = self.text_entry.get().strip()
        if not text:
            return
        
        # Очищаем поле вывода
        self.result_text.delete(1.0, tk.END)
        
        # Выводим исходный текст
        self.result_text.insert(tk.END, f"Исходное сообщение: {text}\n")
        self.result_text.insert(tk.END, f"Длина: {len(text)} символов\n")
        
        # Строим таблицу вероятностей
        table = self.build_dynamic_table(text)
        
        self.result_text.insert(tk.END, "Вероятности появления символов:\n")
        for char, prob in table.items():
            self.result_text.insert(tk.END, f"  '{char}': {prob:.4f}\n")
        
        #self.result_text.insert(tk.END, "\n" + "="*60 + "\n\n")
        
        # Шеннона-Фано
        sf_codes = self.shannon_fano(table)
        self.result_text.insert(tk.END, "Коды Шеннона-Фано:\n")
        for char, code in sf_codes.items():
            self.result_text.insert(tk.END, f"  '{char}': {code}\n")
        
        sf_encoded = self.encode(text, sf_codes)
        sf_decoded = self.decode(sf_encoded, sf_codes)
        
        self.result_text.insert(tk.END, f"\nЗакодировано (Ш-Ф): {sf_encoded}\n")
        self.result_text.insert(tk.END, f"Декодировано: {sf_decoded}\n")
        
        #self.result_text.insert(tk.END, "\n" + "="*60 + "\n\n")
        
        # Хаффман
        huff_codes = self.huffman(table)
        self.result_text.insert(tk.END, "Коды Хаффмана:\n")
        for char, code in huff_codes.items():
            self.result_text.insert(tk.END, f"  '{char}': {code}\n")
        
        huff_encoded = self.encode(text, huff_codes)
        huff_decoded = self.decode(huff_encoded, huff_codes)
        
        self.result_text.insert(tk.END, f"\nЗакодировано (Хаффман): {huff_encoded}\n")
        self.result_text.insert(tk.END, f"Декодировано: {huff_decoded}\n")
        
        #self.result_text.insert(tk.END, "\n" + "="*60 + "\n\n")
        
        # Сравнение эффективности
        ascii_bits = len(text) * 8
        
        self.result_text.insert(tk.END, "Рассчёт и сравнение эффективности:\n")
        self.result_text.insert(tk.END, f"Длина сообщения в ASCII: {ascii_bits} бит\n")
        
        sf_ratio = ascii_bits / len(sf_encoded) if sf_encoded else 0
        self.result_text.insert(tk.END, f"Длина сообщения, закодированного по методу Шеннона-Фано: {len(sf_encoded)} бит, сжатие в {sf_ratio:.2f} раз\n")
        
        huff_ratio = ascii_bits / len(huff_encoded) if huff_encoded else 0
        self.result_text.insert(tk.END, f"Длина сообщения, закодированного по методу Хаффман: {len(huff_encoded)} бит, сжатие в {huff_ratio:.2f} раз\n")
        
        # Итог
        #self.result_text.insert(tk.END, "\n" + "="*60 + "\n")
        if len(huff_encoded) < len(sf_encoded):
            self.result_text.insert(tk.END, "ИТОГ: Метод Хаффмана эффективнее\n")
        elif len(huff_encoded) > len(sf_encoded):
            self.result_text.insert(tk.END, "ИТОГ: Метод Шеннона-Фано эффективнее\n")
        else:
            self.result_text.insert(tk.END, "ИТОГ: Методы одинаково эффективны\n")

def main():
    root = tk.Tk()
    app = SimpleEncoderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()