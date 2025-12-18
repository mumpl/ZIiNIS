import tkinter as tk
from tkinter import scrolledtext, Canvas
from collections import defaultdict

class SimpleEncoderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Кодирование сообщений")
        self.root.geometry("900x700")
        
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
        
        # Хранилище для дерева
        self.sf_tree = None
        
        # Область вывода результатов
        self.result_text = scrolledtext.ScrolledText(root, height=15, width=100, 
                                                    font=("Courier", 10))
        self.result_text.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        
        # Область для дерева Шеннона-Фано
        tree_frame = tk.Frame(root)
        tree_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 20))
        tree_frame.grid_columnconfigure(0, weight=1)
        
        tk.Label(tree_frame, text="Дерево Шеннона-Фано", font=("Arial", 11, "bold")).grid(row=0, column=0, pady=(0, 5))
        
        self.tree_canvas = Canvas(tree_frame, width=850, height=250, bg="white", 
                                 highlightthickness=1, highlightbackground="#ccc")
        self.tree_canvas.grid(row=1, column=0, sticky="nsew")
        
        # Легенда
        legend_frame = tk.Frame(tree_frame)
        legend_frame.grid(row=2, column=0, pady=(5, 0))
        
        tk.Label(legend_frame, text="Легенда:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        
        # Цвета легенды
        colors_frame = tk.Frame(legend_frame)
        colors_frame.pack(side=tk.LEFT)
        
        # Розовый для символов
        color1 = tk.Frame(colors_frame, width=15, height=15, bg="#FFCCCC", relief=tk.RAISED, bd=1)
        color1.pack(side=tk.LEFT, padx=(0, 5))
        tk.Label(colors_frame, text="Символы", font=("Arial", 8)).pack(side=tk.LEFT, padx=(0, 15))
        
        # Голубой для промежуточных узлов
        color2 = tk.Frame(colors_frame, width=15, height=15, bg="#CCE5FF", relief=tk.RAISED, bd=1)
        color2.pack(side=tk.LEFT, padx=(0, 5))
        tk.Label(colors_frame, text="Промежуточные узлы", font=("Arial", 8)).pack(side=tk.LEFT, padx=(0, 15))
        
        # Красный для кодов
        color3 = tk.Frame(colors_frame, width=15, height=15, bg="red", relief=tk.RAISED, bd=1)
        color3.pack(side=tk.LEFT, padx=(0, 5))
        tk.Label(colors_frame, text="Код на связи", font=("Arial", 8)).pack(side=tk.LEFT)
    
    def build_dynamic_table(self, text):
        """Таблица вероятностей символов"""
        freq = defaultdict(int)
        for char in text:
            freq[char] += 1
        
        total = len(text)
        table = {char: round(count/total, 4) for char, count in freq.items()}
        return dict(sorted(table.items(), key=lambda x: x[1], reverse=True))
    
    def shannon_fano(self, table):
        """Метод Шеннона-Фано с построением дерева"""
        items = list(table.items())
        codes = {char: "" for char in table.keys()}
        
        def split(start, end, parent=None, side=None):
            if end - start <= 1:
                # Лист дерева (символ)
                node = {
                    'symbol': items[start][0] if start == end-1 else '',
                    'prob': items[start][1] if start == end-1 else sum(items[i][1] for i in range(start, end)),
                    'code': parent['code'] + side if parent else '',
                    'children': [],
                    'is_leaf': True
                }
                if parent:
                    parent['children'].append(node)
                return node
            
            # Внутренний узел
            total = sum(items[i][1] for i in range(start, end))
            partial = 0
            split_idx = start
            
            for i in range(start, end):
                partial += items[i][1]
                if partial >= total / 2:
                    split_idx = i + 1
                    break
            
            node = {
                'symbol': '',
                'prob': total,
                'code': parent['code'] + side if parent else '',
                'children': [],
                'is_leaf': False
            }
            
            if parent:
                parent['children'].append(node)
            
            # Присваиваем коды
            for i in range(start, split_idx):
                codes[items[i][0]] += "1"
            for i in range(split_idx, end):
                codes[items[i][0]] += "0"
            
            # Рекурсивно строим левую и правую части
            left_child = split(start, split_idx, node, '1')
            right_child = split(split_idx, end, node, '0')
            
            return node
        
        # Строим дерево
        root_node = split(0, len(items))
        return codes, root_node
    
    def huffman(self, table):
        """Метод Хаффмана (упрощенный, без дерева)"""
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
        def build_codes(node, prefix=""):
            if node.left is None and node.right is None:
                codes[node.symbol] = prefix
                return
            build_codes(node.left, prefix + "0")
            build_codes(node.right, prefix + "1")
        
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
    
    def draw_sf_tree(self):
        """Рисует дерево Шеннона-Фано на canvas"""
        self.tree_canvas.delete("all")
        
        if not self.sf_tree:
            self.tree_canvas.create_text(425, 125, text="Дерево не построено. Нажмите 'Закодировать'", 
                                        fill="gray", font=("Arial", 10))
            return
        
        # Собираем все узлы дерева
        all_nodes = []
        
        def collect_nodes(node, depth=0):
            node['depth'] = depth
            all_nodes.append(node)
            for child in node.get('children', []):
                collect_nodes(child, depth + 1)
        
        collect_nodes(self.sf_tree)
        
        # Находим максимальную глубину дерева
        max_depth = max(node['depth'] for node in all_nodes)
        
        # Рассчитываем позиции для каждого узла
        canvas_width = 850
        canvas_height = 250
        
        for node in all_nodes:
            depth = node['depth']
            
            # Находим все узлы на этом уровне
            level_nodes = [n for n in all_nodes if n['depth'] == depth]
            index = level_nodes.index(node)
            
            # Распределяем узлы по ширине canvas
            node['x'] = canvas_width * (index + 1) / (len(level_nodes) + 1)
            
            # Распределяем узлы по высоте (больше места для глубоких деревьев)
            vertical_spacing = min(60, canvas_height / (max_depth + 2))
            node['y'] = 30 + depth * vertical_spacing
        
        # Рисуем связи между узлами
        for node in all_nodes:
            for child in node.get('children', []):
                # Линия от родителя к ребенку
                self.tree_canvas.create_line(
                    node['x'], node['y'] + 10,
                    child['x'], child['y'] - 10,
                    fill="black", width=2
                )
                
                # Код на связи (0 или 1)
                mid_x = (node['x'] + child['x']) / 2
                mid_y = (node['y'] + child['y']) / 2
                code_text = child.get('code', '')[-1] if child.get('code', '') else ''
                
                if code_text:
                    self.tree_canvas.create_text(
                        mid_x, mid_y,
                        text=code_text,
                        font=("Arial", 10, "bold"),
                        fill="red"
                    )
        
        # Рисуем узлы
        for node in all_nodes:
            symbol = node.get('symbol', '')
            prob = node.get('prob', 0)
            
            # Определяем цвет узла
            if node.get('is_leaf', False) and symbol:
                # Лист с символом
                fill_color = "#FFCCCC"
                if symbol:
                    label = f"'{symbol}'\n{prob:.4f}"
                else:
                    label = f"{prob:.4f}"
                radius = 20
                font_size = 8
            else:
                # Внутренний узел
                fill_color = "#CCE5FF"
                label = f"{prob:.4f}"
                radius = 18
                font_size = 8
            
            # Рисуем круг (узел)
            self.tree_canvas.create_oval(
                node['x'] - radius, node['y'] - radius,
                node['x'] + radius, node['y'] + radius,
                fill=fill_color, outline="black", width=2
            )
            
            # Текст внутри узла
            self.tree_canvas.create_text(
                node['x'], node['y'],
                text=label,
                font=("Arial", font_size),
                justify="center"
            )
            
            # Показываем полный код для листьев
            if node.get('is_leaf', False) and symbol:
                code = node.get('code', '')
                if code:
                    self.tree_canvas.create_text(
                        node['x'], node['y'] + radius + 12,
                        text=f"Код: {code}",
                        font=("Arial", 8),
                        fill="blue"
                    )
    
    def encode_message(self):
        """Основная функция обработки"""
        text = self.text_entry.get().strip()
        if not text:
            return
        
        # Очищаем поле вывода
        self.result_text.delete(1.0, tk.END)
        
        # Выводим исходный текст
        self.result_text.insert(tk.END, f"Исходное сообщение: {text}\n")
        self.result_text.insert(tk.END, f"Длина: {len(text)} символов\n\n")
        
        # Строим таблицу вероятностей
        table = self.build_dynamic_table(text)
        
        self.result_text.insert(tk.END, "Вероятности появления символов:\n")
        for char, prob in table.items():
            self.result_text.insert(tk.END, f"  '{char}': {prob:.4f}\n")
        
        # Шеннона-Фано
        sf_codes, self.sf_tree = self.shannon_fano(table)
        self.result_text.insert(tk.END, "\nКоды Шеннона-Фано:\n")
        for char, code in sf_codes.items():
            self.result_text.insert(tk.END, f"  '{char}': {code}\n")
        
        sf_encoded = self.encode(text, sf_codes)
        sf_decoded = self.decode(sf_encoded, sf_codes)
        
        self.result_text.insert(tk.END, f"\nЗакодировано (Шеннона-Фано): {sf_encoded}\n")
        self.result_text.insert(tk.END, f"Длина: {len(sf_encoded)} бит\n")
        self.result_text.insert(tk.END, f"Декодировано: {sf_decoded}\n\n")
        
        # Хаффман
        huff_codes = self.huffman(table)
        self.result_text.insert(tk.END, "Коды Хаффмана:\n")
        for char, code in huff_codes.items():
            self.result_text.insert(tk.END, f"  '{char}': {code}\n")
        
        huff_encoded = self.encode(text, huff_codes)
        huff_decoded = self.decode(huff_encoded, huff_codes)
        
        self.result_text.insert(tk.END, f"\nЗакодировано (Хаффман): {huff_encoded}\n")
        self.result_text.insert(tk.END, f"Длина: {len(huff_encoded)} бит\n")
        self.result_text.insert(tk.END, f"Декодировано: {huff_decoded}\n\n")
        
        # Сравнение эффективности
        ascii_bits = len(text) * 8
        
        self.result_text.insert(tk.END, "Рассчёт и сравнение эффективности:\n")
        self.result_text.insert(tk.END, f"Длина сообщения в ASCII: {ascii_bits} бит\n")
        
        sf_ratio = ascii_bits / len(sf_encoded) if sf_encoded else 0
        self.result_text.insert(tk.END, f"Длина сообщения, закодированного по методу Шеннона-Фано: {len(sf_encoded)} бит, сжатие в {sf_ratio:.2f} раз\n")
        
        huff_ratio = ascii_bits / len(huff_encoded) if huff_encoded else 0
        self.result_text.insert(tk.END, f"Длина сообщения, закодированного по методу Хаффман: {len(huff_encoded)} бит, сжатие в {huff_ratio:.2f} раз\n\n")
        
        # Итог
        if len(huff_encoded) < len(sf_encoded):
            self.result_text.insert(tk.END, "ИТОГ: Метод Хаффмана эффективнее\n")
        elif len(huff_encoded) > len(sf_encoded):
            self.result_text.insert(tk.END, "ИТОГ: Метод Шеннона-Фано эффективнее\n")
        else:
            self.result_text.insert(tk.END, "ИТОГ: Методы одинаково эффективны\n")
        
        # Рисуем дерево Шеннона-Фано
        self.draw_sf_tree()

def main():
    root = tk.Tk()
    app = SimpleEncoderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()