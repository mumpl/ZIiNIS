from decimal import Decimal, getcontext
from collections import Counter

#точность вычислений
getcontext().prec = 100

#вероятности
def calculate_probabilities(message):
    counts = Counter(message)
    total = len(message)
    return {ch: Decimal(count)/Decimal(total) for ch, count in counts.items()}

#интервалы для каждого
def build_intervals(probs):
    intervals = {}
    low = Decimal(0)
    for ch, p in sorted(probs.items()):
        intervals[ch] = (low, low + p)
        low += p
    return intervals

#Новый low = текущий low + (ширина интервала) * low_символа
#Новый high = текущий low + (ширина интервала) * high_символа
def arithmetic_encode(message, intervals):
    low = Decimal(0)
    high = Decimal(1)
    steps = []
    for ch in message:
        l, h = intervals[ch]
        prev_low = low
        low, high = low + (high - low) * l, low + (high - low) * h
        steps.append((low, high, ch))
    code = low
    return code, steps

#Находим символ, чей интервал содержит code
#даляем влияние этого символа
#code = (code - low_символа) / (ширина_интервала_символа)
def arithmetic_decode(code, length, intervals):
    message = ''
    steps = []
    for _ in range(length):
        for ch, (l, h) in intervals.items():
            if l <= code < h:
                message += ch
                steps.append((code, ch))
                code = (code - l) / (h - l)
                break
    return message, steps

def visualize_intervals(steps, scale_len=60):
    # Строим шкалу: символы помещаем в интервал на текущем отрезке
    for low, high, ch in steps:
        scale = [' '] * scale_len
        start = int(low * scale_len)
        end = int(high * scale_len)
        for i in range(start, max(end, start+1)):
            scale[i] = ch
        print(''.join(scale) + f"  ← {ch}")

def print_results(msg, composite_msg):
    for idx, message in enumerate([msg, composite_msg], 1):
        print(f"\n=== Часть {idx}: {'отдельное сообщение' if idx == 1 else 'составное сообщение'} ===\n")
        probs = calculate_probabilities(message)
        for ch, p in sorted(probs.items(), key=lambda x: -x[1]):
            print(f"{ch}: p = {p:.5f}")
        
        intervals = build_intervals(probs)
        code, encode_steps = arithmetic_encode(message, intervals)
        decoded, decode_steps = arithmetic_decode(code, len(message), intervals)
        
        print(f"\nЗакодированное число: {code}")
        print(f"Расшифрованное сообщение: {decoded}\n")
        
        print("Шаги кодирования/декодирования:")
        for low, high, ch in encode_steps:
            print(f"[{low:.10f}, {high:.10f}] - {ch}")
        
        
        efficiency = Decimal(len(message)) / Decimal(len(str(code))) * 100
        print(f"\nЭффективность сжатия арифметическим методом: {efficiency:.2f}%")

if __name__ == "__main__":
    msg = input("Введите отдельное сообщение для сжатия: ").strip()
    composite_msg = input("Введите составное сообщение (конкатенация): ").strip()
    print_results(msg, composite_msg)
