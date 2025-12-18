import math
import random
from typing import List, Tuple

def main():
    k = 6
    columns = 5
    message_bytes = 15
    message_bits = message_bytes * 8

    msg = "101011010010110010100101101001011010010110100101101001011010010110100101101001011010010110100101101001011010010110111011"
    print("Исходное сообщение:")
    print(msg + "\n")

    words = split_message(msg, k)
    print(f"Разбиение на {len(words)} информационных слов по {k} бит:")
    for w in words:
        print(w)
    print()

    r = hamming_r(k)
    n = k + r
    check_matrix = build_check_matrix(n)
    print("Проверочная матрица H:")
    print_matrix(check_matrix)
    print()

    codewords = []
    for i in range(len(words)):
        codewords.append(encode_hamming(words[i], check_matrix, k))

    print("Кодовые слова:")
    for w in codewords:
        print_array(w)
    print()

    full_data = []
    for w in codewords:
        full_data.extend(w)
    
    rows = math.ceil(len(full_data) / columns)

    print("Матрица до перемежения:")
    print_interleaver_matrix(full_data, rows, columns)

    interleaved = interleave_flat(full_data, columns)

    print("\nМатрица после перемежения:")
    print_deinterleaver_matrix(interleaved, rows, columns)

    print("\nСтрока после перемежения:")
    print_array(interleaved)

    # Сохраняем оригинальные полные данные для сравнения
    original_full_data = full_data.copy()

    for error_len in [3, 4, 5]:
        print(f"\n Ошибка длиной {error_len} бит")
        corrupted = interleaved.copy()
        error_pos = random.randint(0, len(corrupted) - error_len)
        for i in range(error_pos, error_pos + error_len):
            corrupted[i] ^= 1

        print(f"Ошибка с позиции {error_pos}, длина = {error_len}")
        print("Строка с ошибками:")
        print_array(corrupted)

        # АНАЛИЗ ДО КОРРЕКЦИИ
        deinterleaved_before_correction = deinterleave_flat(corrupted, columns)
        received_before_correction = []
        for i in range(len(codewords)):
            start_idx = i * n
            end_idx = start_idx + n
            received_before_correction.append(deinterleaved_before_correction[start_idx:end_idx])

        # Подсчет ошибок до коррекции
        errors_before_correction = 0
        for i in range(len(codewords)):
            errors_before_correction += count_bit_differences(codewords[i], received_before_correction[i])

        # КОРРЕКЦИЯ ОШИБОК
        received = [arr.copy() for arr in received_before_correction]
        corrected_words = 0

        for i in range(len(received)):
            original_word = received[i].copy()
            received[i] = correct_hamming(received[i], check_matrix, k)
            if original_word != received[i]:
                corrected_words += 1

        # Восстановление полной последовательности после коррекции
        restored_full_data = []
        for arr in received:
            restored_full_data.extend(arr)
        
        deinterleaved_after_correction = deinterleave_flat(restored_full_data, columns)

        # Сравнение на уровне полных данных
        full_data_errors = count_bit_differences(original_full_data, deinterleaved_after_correction)

        # Восстановление информационного сообщения для сравнения
        restored = "".join(decode_words(received, k))
        print("\nИсправленное сообщение:")
        print(restored)

        msg_diff = count_bit_differences_str(msg, restored)
        print(f"Количество отличных битов в сообщении: {msg_diff}")

        # Анализ эффективности
        efficiency = 100.0 * (1 - msg_diff / len(msg))
        print(f"Эффективность восстановления: {efficiency:.2f}%")

    print(f"\nГруппы ошибок")
    experiments = 35
    total_overall_diff = 0
    total_overall_runs = 0

    for error_len in [3, 4, 5]:
        total_diff = 0
        total_full_data_errors = 0

        for exp in range(experiments):
            corrupted = interleaved.copy()
            error_pos = random.randint(0, len(corrupted) - error_len)
            for i in range(error_pos, error_pos + error_len):
                corrupted[i] ^= 1

            deinterleaved = deinterleave_flat(corrupted, columns)

            received = []
            for i in range(len(codewords)):
                start_idx = i * n
                end_idx = start_idx + n
                received.append(deinterleaved[start_idx:end_idx])

            for i in range(len(received)):
                received[i] = correct_hamming(received[i], check_matrix, k)

            # Анализ на уровне полных данных
            restored_full_data = []
            for arr in received:
                restored_full_data.extend(arr)
            full_data_errors = count_bit_differences(original_full_data, restored_full_data)
            total_full_data_errors += full_data_errors

            # Анализ на уровне информационного сообщения
            restored = "".join(decode_words(received, k))
            diff = count_bit_differences_str(msg, restored)
            total_diff += diff

        percent_errors = 100.0 * ((total_diff / experiments) / len(msg))
        percent_full_data_errors = 100.0 * ((total_full_data_errors / experiments) / len(original_full_data))

        print(f"Длина пакета ошибок = {error_len} бит (попыток = {experiments}):")
        print(f"   Неисправленных ошибок в сообщении: {percent_errors:.2f}%")

        total_overall_diff += total_diff
        total_overall_runs += experiments

    avg_all = total_overall_diff / total_overall_runs
    print(f"\nЭффективность перемежения: {100.0 * (1 - avg_all / len(msg)):.2f}%")

# Вспомогательные функции

def count_bit_differences(a: List[int], b: List[int]) -> int:
    if len(a) != len(b):
        raise ValueError("Массивы должны быть одинаковой длины")

    count = 0
    for i in range(len(a)):
        if a[i] != b[i]:
            count += 1
    return count

def count_bit_differences_str(a: str, b: str) -> int:
    count = 0
    for i in range(len(a)):
        if a[i] != b[i]:
            count += 1
    return count

# --- Код Хемминга ---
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

# --- Перемежение / деперемежение ---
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

# --- Вспомогательные функции ---
def generate_random_binary_string(length: int) -> str:
    return ''.join(random.choice('01') for _ in range(length))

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

def print_matrix(M: List[List[int]]):
    for row in M:
        print(''.join(str(x) for x in row))

def print_array(arr: List[int]):
    print(''.join(str(x) for x in arr))

def print_interleaver_matrix(data: List[int], rows: int, columns: int):
    idx = 0
    for i in range(rows):
        for j in range(columns):
            if idx < len(data):
                print(data[idx], end='')
            else:
                print(' ', end='')
            idx += 1
        print()

def print_deinterleaver_matrix(data: List[int], rows: int, columns: int):
    matrix = [[0] * columns for _ in range(rows)]
    idx = 0
    for j in range(columns):
        for i in range(rows):
            if idx < len(data):
                matrix[i][j] = data[idx]
                idx += 1

    for i in range(rows):
        for j in range(columns):
            print(matrix[i][j], end='')
        print()

def remove_parity_bits(coded_data: List[int], k: int, r: int) -> str:
    n = k + r
    total_blocks = len(coded_data) // n
    result = ""

    for block in range(total_blocks):
        for i in range(1, n + 1):
            if not is_power_of_two(i):
                bit = coded_data[block * n + (i - 1)]
                result += str(bit)

    return result

if __name__ == "__main__":
    main()