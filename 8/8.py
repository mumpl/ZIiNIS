import time
import locale
import sys

class StringConverter:
    @staticmethod
    def string_to_ascii(message):
        """Конвертация строки в бинарное представление (Windows-1251)"""
        try:
            # Используем кодировку Windows-1251
            byte_string = message.encode('cp1251')
            bin_string = ''.join(format(byte, '08b') for byte in byte_string)
            return bin_string
        except UnicodeEncodeError:
            # Если не удается закодировать в cp1251, используем utf-8
            byte_string = message.encode('utf-8')
            bin_string = ''.join(format(byte, '08b') for byte in byte_string)
            return bin_string

class BWT:
    @staticmethod
    def get_shifts_matrix_w1(message):
        """Создание матрицы всех циклических сдвигов"""
        message_matrix = []
        current = message
        
        for i in range(len(message)):
            message_matrix.append(current)
            current = current[1:] + current[0]  # Циклический сдвиг влево
            
        return message_matrix

    @staticmethod
    def get_sort_matrix_w(matrix):
        """Сортировка матрицы в лексикографическом порядке"""
        return sorted(matrix)

    @staticmethod
    def get_last_column_mk(matrix):
        """Извлечение последнего столбца матрицы"""
        last_column = ""
        for row in matrix:
            last_column += row[-1]  # Последний символ каждой строки
        return last_column

    @staticmethod
    def get_z_row_m(matrix, row_number):
        """Получение строки с заданным номером"""
        if 1 <= row_number <= len(matrix):
            return matrix[row_number - 1]
        return ""

    @staticmethod
    def get_z_row_position(source_string, matrix):
        """Поиск позиции исходной строки в матрице"""
        try:
            return matrix.index(source_string) + 1
        except ValueError:
            return -1

    @staticmethod
    def get_decoding_matrix(message):
        """Восстановление матрицы для декодирования"""
        message_matrix = [""] * len(message)
        
        for i in range(len(message)):
            message_matrix = BWT.add_mk_to_matrix_from_left(message, message_matrix)
            BWT.print_matrix(message_matrix)
            message_matrix = BWT.get_sort_matrix_w(message_matrix)
            
        return message_matrix

    @staticmethod
    def add_mk_to_matrix_from_left(mk, matrix):
        """Добавление символов Mk слева к матрице"""
        new_matrix = []
        for i in range(len(matrix)):
            new_matrix.append(mk[i] + matrix[i])
        return new_matrix

    @staticmethod
    def print_matrix(matrix):
        """Вспомогательный метод для печати матрицы"""
        for row in matrix:
            print(row)
        print()

class MatrixOperations:
    @staticmethod
    def print_matrix(matrix):
        """Печать матрицы"""
        for row in matrix:
            print(row)
        print()

def run_bwt_test(input_str):
    """Тестирование прямого и обратного преобразования BWT"""
    
    print(f"-----------------------Работа со строкой: {input_str}")
    print(f"M = {input_str} | k = {len(input_str)}")

    # === Прямое преобразование (сжатие) ===
    coding_start = time.time()

    print(f"1. Формируем таблицу W1 ({len(input_str)}x{len(input_str)}) — все циклические сдвиги:")
    W1 = BWT.get_shifts_matrix_w1(input_str)
    MatrixOperations.print_matrix(W1)

    print("2. Сортируем строки таблицы W1 и получаем W2:")
    W2 = BWT.get_sort_matrix_w(W1)
    MatrixOperations.print_matrix(W2)

    print("3. Извлекаем последний столбец Mk и вычисляем позицию исходной строки z:")
    Mk = BWT.get_last_column_mk(W2)
    z = BWT.get_z_row_position(input_str, W2)
    encoded = Mk + str(z)

    print(f"Mk = {Mk}\nz = {z}")
    print(f"Результат кодирования: {encoded}")

    coding_time = time.time() - coding_start

    # === Обратное преобразование (декодирование) ===
    print("\n\tОбратное преобразование\n")
    decoding_start = time.time()

    matrix_w_length = len(input_str)
    getted_message = encoded[:matrix_w_length]

    print(f"4. Восстанавливаем таблицу по Mk = {getted_message}")
    W = BWT.get_decoding_matrix(getted_message)
    MatrixOperations.print_matrix(W)

    z_num = int(encoded[matrix_w_length:])
    decoded = BWT.get_z_row_m(W, z_num)

    print(f"Имея z = {z_num}, восстанавливаем исходное сообщение: M = '{decoded}'")

    decoding_time = time.time() - decoding_start

    print(f"\nВремя прямого преобразования: {coding_time * 1000:.2f} мс")
    print(f"Время обратного преобразования: {decoding_time * 1000:.2f} мс\n")
    
    return decoded

def main():
    """Основная функция"""
    # Настройка локализации для корректной работы с кириллицей
    try:
        locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')
    except:
        try:
            locale.setlocale(locale.LC_ALL, 'Russian_Russia.1251')
        except:
            pass

    # Тестирование на различных строках
    test_strings = ["Елизавета", "Авчинник", "летоисчисление"]
    
    for test_str in test_strings:
        run_bwt_test(test_str)

    # Тестирование с бинарным представлением
    input_str = "лет"
    print(f"\n3 первых символа слова по варианту: {input_str}")
    
    binary_string = StringConverter.string_to_ascii(input_str)
    print(f"Бинарное представление по ASCII: {binary_string}\n")
    
    run_bwt_test(binary_string)

if __name__ == "__main__":
    main()