import time

#Добавляет указанное количество символов из скользящего окна в буфер
def to_add_symbols(symbol_amount, buffer, sliding_window):
    symbol_amount = min(symbol_amount, len(sliding_window))
    buffer += sliding_window[:symbol_amount]
    return buffer, sliding_window[symbol_amount:]

#Обрезает буфер до заданного размера, оставляя только последние size символов
def to_check_buffer_size(size, buffer):
    return buffer[-size:]

#ищет наибольшее совпадение
def to_search_symbols(buffer, sliding_window):
    max_len = 0
    index = 0
    next_symbol = sliding_window[0]

    for i in range(len(buffer)):
        length = 0
        while (i + length < len(buffer) and
               length < len(sliding_window) and
               buffer[i + length] == sliding_window[length]):
            length += 1

        if length > max_len:
            max_len = length
            index = i + 1
            if length < len(sliding_window):
                next_symbol = sliding_window[length]
            else:
                next_symbol = ''

    return index, max_len, next_symbol if next_symbol else ' '


def main():
    print("Программа сжатия методом Лемпеля-Зива (LZ77)\n")

    input_text = input("Введите текст для сжатия:\n")

    dictionary_size = int(input("\nВведите размер словаря (n1): "))
    window_size = int(input("Введите размер буфера (n2): "))

    main_dictionary = "0" * dictionary_size
    sliding_window = input_text[:window_size]
    after_window = input_text[window_size:]

    print("\nСжатие методом ЛЗ:\n")

    encoded = ""
    start_encode = time.time()

    while sliding_window:
        index_start, ext_length, next_symbol = to_search_symbols(main_dictionary, sliding_window)

        total = ext_length + 1

        main_dictionary, sliding_window = to_add_symbols(total, main_dictionary, sliding_window)
        main_dictionary = to_check_buffer_size(dictionary_size, main_dictionary)

        sliding_window, after_window = to_add_symbols(total, sliding_window, after_window)
        sliding_window = to_check_buffer_size(window_size, sliding_window)

        token = f"{index_start:03}{ext_length:03}{next_symbol}"
        encoded += token

        print(f"{main_dictionary} |\t{sliding_window}\t| {token}")

    end_encode = time.time()

    print("\nИтоговое сжатое сообщение:", encoded)

    # Распаковка 
    print("\nРаспаковка...\n")

    unwrapped = ""
    main_dictionary = "0" * dictionary_size
    start_decode = time.time()

    step = 7  # 3 цифры + 3 цифры + символ
    triple_count = len(encoded) // step

    for i in range(triple_count):
        index_start = int(encoded[i * step:i * step + 3])
        ext_length = int(encoded[i * step + 3:i * step + 6])
        next_symbol = encoded[i * step + 6]

        if index_start == 0 and ext_length == 0:
            temp = next_symbol
        else:
            start = index_start - 1
            temp = main_dictionary[start:start + ext_length] + next_symbol

        unwrapped += temp
        main_dictionary += temp
        main_dictionary = to_check_buffer_size(dictionary_size, main_dictionary)

        print(f"{index_start:03}{ext_length:03}{next_symbol} |\t{main_dictionary}\t| {unwrapped}")

    end_decode = time.time()

    # Итоги 
    print("\n--- Итоги ---")
    print(f"Время сжатия: {(end_encode - start_encode)*1000:.2f} мс")
    print(f"Время распаковки: {(end_decode - start_decode)*1000:.2f} мс")
    print(f"Исходное сообщение: {len(input_text)} символов")
    print(f"Сжатое сообщение: {len(encoded)} символов")
    print(f"Эффективность: {len(input_text)/len(encoded)*100:.2f} %")


if __name__ == "__main__":
    main()
