import math
from collections import defaultdict
from typing import Dict, List, Tuple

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

def print_table(table: Dict[str, float], title: str):
    """Вывод таблицы вероятностей"""
    print(f"\n{title}")
    for char, prob in table.items():
        print(f"{char} : {prob}")

# Метод Шеннона-Фано
def shannon_fano(table: Dict[str, float]) -> Dict[str, str]:
    """Кодирование методом Шеннона-Фано"""
    # Преобразуем словарь в список для работы с индексами
    items = list(table.items())
    codes = {char: "" for char in table.keys()}
    
    def shannon_split(start: int, end: int):
        if end - start <= 1:
            return
        
        # Вычисляем общую вероятность для сегмента
        total = sum(items[i][1] for i in range(start, end))
        
        partial = 0
        split = start
        
        # Находим точку разделения
        for i in range(start, end):
            partial += items[i][1]
            if partial >= total / 2:
                split = i + 1
                break
        
        # Присваиваем коды
        for i in range(start, split):
            char = items[i][0]
            codes[char] += "1"
        
        for i in range(split, end):
            char = items[i][0]
            codes[char] += "0"
        
        # Рекурсивно обрабатываем обе части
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
    # Создаем начальные узлы
    nodes = [Node(char, prob) for char, prob in table.items()]
    
    while len(nodes) > 1:
        # Сортируем по возрастанию вероятности
        nodes.sort(key=lambda x: x.probability)
        
        # Берем два узла с наименьшими вероятностями
        left = nodes.pop(0)
        right = nodes.pop(0)
        
        # Создаем родительский узел
        parent = Node(left.symbol + right.symbol, left.probability + right.probability)
        parent.left = left
        parent.right = right
        
        nodes.append(parent)
    
    # Строим коды на основе дерева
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
    # Создаем обратное отображение (код -> символ)
    reverse_codes = {code: char for char, code in codes.items()}
    
    result = []
    current = ""
    
    for bit in encoded:
        current += bit
        if current in reverse_codes:
            result.append(reverse_codes[current])
            current = ""
    
    return ''.join(result)

def main():
    text = "АвчинникЕлизавета"
    print("Исходное сообщение:", text)
    
    # Динамические вероятности из самого сообщения
    dynamic_table = build_dynamic_table(text)
    print_table(dynamic_table, "Вероятности появления символов")
    
    # Шеннона-Фано
    sf_codes = shannon_fano(dynamic_table)
    print("\nКоды по методу Шеннона–Фано:")
    for char, code in sf_codes.items():
        print(f"{char} : {code}")
    
    # Хаффмана
    huff_codes = huffman(dynamic_table)
    print("\nКоды по методу Хаффмана:")
    for char, code in huff_codes.items():
        print(f"{char} : {code}")
    
    # Прямое кодирование
    sf_encoded = encode(text, sf_codes)
    hf_encoded = encode(text, huff_codes)
    
    print(f"\n1. Сообщение, закодированное по методу Шеннона-Фано: {sf_encoded}")
    
    print(f"\n2. Сообщение, закодированное по методу Хаффмана: {hf_encoded}")
    
    # Обратное преобразование
    print(f"\nДекодирование (1): {decode(sf_encoded, sf_codes)}")
    print(f"Декодирование (2): {decode(hf_encoded, huff_codes)}")
    
    # Эффективность относительно ASCII
    ascii_bits = len(text) * 8  # Для UTF-8 обычно больше, но оставим как в оригинале
    print("\nРассчет эффективности:")
    print(f"Длина сообщения в ASCII: {ascii_bits} бит")
    print(f"Длина сообщения, закодированного по методу Шеннона–Фано: {len(sf_encoded)} бит (сжатие: {ascii_bits / len(sf_encoded):.2f} раз)")
    print(f"Длина сообщения, закодированного по методу Хаффмана: {len(hf_encoded)} бит (сжатие: {ascii_bits / len(hf_encoded):.2f} раз)")
    
    # Ожидание ввода (аналог Console.ReadKey())
    input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()