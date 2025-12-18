import time
import tkinter as tk
from tkinter import scrolledtext

class StringConverter:
    @staticmethod
    def StringToASCII(message):
        try:
            byte_string = message.encode('windows-1251')
            bin_string = ""
            for byte in byte_string:
                bin_string += format(byte, '08b')  # 8-битное двоичное представление
            return bin_string
        except UnicodeEncodeError:
            # Если не получается в windows-1251, пробуем другие кодировки
            try:
                byte_string = message.encode('cp866')
                bin_string = ""
                for byte in byte_string:
                    bin_string += format(byte, '08b')
                return bin_string
            except:
                # В крайнем случае используем utf-8
                byte_string = message.encode('utf-8')
                bin_string = ""
                for byte in byte_string:
                    bin_string += format(byte, '08b')
                return bin_string

class BWT:
    @staticmethod
    def GetShiftsMatrixW1(message):
        messageMatrix = [""] * len(message)
        current_message = message
        
        for i in range(len(message)):
            messageMatrix[i] = current_message
            current_message = current_message[1:] + current_message[0]
            
        return messageMatrix

    @staticmethod
    def GetSortMatrixW(matrix):
        return sorted(matrix)

    @staticmethod
    def GetLastColumnMk(matrix):
        lastColumn = ""
        for row in matrix:
            lastColumn += row[-1]
        return lastColumn

    @staticmethod
    def GetZRowM(matrix, rowNumber):
        zRow = ""
        for i in range(len(matrix)):
            if i == rowNumber - 1:
                zRow = matrix[i]
                break
        return zRow

    @staticmethod
    def GetZRowPosition(sourceStringM, matrix):
        for i in range(len(matrix)):
            if matrix[i] == sourceStringM:
                return i
        return -1

    @staticmethod
    def GetDecodingMatrix(message, output_callback=None):
        messageMatrix = [""] * len(message)
        
        for i in range(len(message)):
            messageMatrix = BWT.AddMkToMatrixFromLeft(message, messageMatrix)
            if output_callback:
                output_callback(f"Шаг {i+1} - после добавления символов слева:\n")
                output_callback(MatrixOperations.PrintMatrix(messageMatrix))
            messageMatrix = BWT.GetSortMatrixW(messageMatrix)
            if output_callback:
                output_callback(f"Шаг {i+1} - после сортировки:\n")
                output_callback(MatrixOperations.PrintMatrix(messageMatrix))
                output_callback("\n")  # Добавляем пустую строку между шагами
            
        return messageMatrix

    @staticmethod
    def AddMkToMatrixFromLeft(Mk, matrix):
        new_matrix = [""] * len(matrix)
        for i in range(len(matrix)):
            new_matrix[i] = Mk[i] + matrix[i]
        return new_matrix

class MatrixOperations:
    @staticmethod
    def PrintMatrix(matrix):
        output_text = ""
        for row in matrix:
            output_text += row + "\n"
        output_text += "\n"
        return output_text

class BWTApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BWT преобразование")
        self.root.geometry("800x600")
        
        self.setup_ui()
        
    def setup_ui(self):
        # Основной фрейм
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Текстовая область для вывода
        self.output_text = scrolledtext.ScrolledText(
            main_frame, 
            wrap=tk.WORD, 
            font=("Courier New", 10),
            width=80, 
            height=30
        )
        self.output_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Фрейм для кнопок
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Кнопка запуска тестов
        run_button = tk.Button(
            button_frame, 
            text="Запустить тесты", 
            command=self.run_tests,
            font=("Arial", 12)
        )
        run_button.pack(side=tk.LEFT, padx=5)
        
    def clear_output(self):
        self.output_text.delete(1.0, tk.END)
        
    def append_output(self, text):
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.root.update()
        
    def RunBWTTest(self, input_str):
        coding_time_start = time.time()
        decoding_time_start = 0
        coding_time_elapsed = 0
        decoding_time_elapsed = 0
        
        self.append_output(f"Строка: {input_str}\n")
        self.append_output(f"M = {input_str}, k = {len(input_str)}\n\n")
        
        #сжатие
        self.append_output(f"1. Таблица W1 ({len(input_str)}x{len(input_str)}):\n")
        W1 = BWT.GetShiftsMatrixW1(input_str)
        self.append_output(MatrixOperations.PrintMatrix(W1))
        
        self.append_output("2. Сортировкой строк таблицы W1 получаем таблицу W2:\n")
        W2 = BWT.GetSortMatrixW(W1)
        self.append_output(MatrixOperations.PrintMatrix(W2))
        
        self.append_output("3. Извлекаем последний столбец Mk и вычисляем позицию исходной строки z:\n")
        Mk = BWT.GetLastColumnMk(W2)
        z = BWT.GetZRowPosition(input_str, W2) + 1
        encoded = Mk + str(z)
        
        self.append_output(f"Mk = {Mk}\n")
        self.append_output(f"z = {z}\n")
        self.append_output(f"Результат кодирования: {encoded}\n")
        
        coding_time_elapsed = (time.time() - coding_time_start) * 1000  # в миллисекунды
        
        #декодирование
        self.append_output("Декодирование\n\n")
        decoding_time_start = time.time()
        
        matrixWLength = len(input_str)
        gettedMessage = encoded[:matrixWLength]
        
        self.append_output(f"4. Восстанавливаем таблицу по Mk = {gettedMessage}\n")
        #self.append_output("Процесс восстановления таблицы:\n\n")
        
        # Передаем callback для вывода промежуточных матриц
        W = BWT.GetDecodingMatrix(gettedMessage, output_callback=self.append_output)
        
        zNum = int(encoded[matrixWLength:])
        decoded = BWT.GetZRowM(W, zNum)
        
        self.append_output(f"z = {zNum} => исходное сообщение: M = '{decoded}'\n")
        
        decoding_time_elapsed = (time.time() - decoding_time_start) * 1000  
        
        self.append_output(f"\nВремя сжатия: {coding_time_elapsed:.2f} мс\n")
        self.append_output(f"Время декодирования: {decoding_time_elapsed:.2f} мс\n")
        self.append_output("=" * 60 + "\n\n")
        
    def run_tests(self):
        self.clear_output()
        
        self.RunBWTTest("ЕЛИЗАВЕТА")
        self.RunBWTTest("АВЧИННИК")
        self.RunBWTTest("летоисчисление")
        
        input_str = "лет"
        
        binaryString = StringConverter.StringToASCII(input_str)
        
        self.append_output(f"\n3 первых символа слова по варианту: {input_str}\n")
        self.append_output(f"Бинарное представление в ASCII: {binaryString}\n\n")
        
        self.RunBWTTest(binaryString)
        
    def run(self):
        self.root.mainloop()

def main():
    app = BWTApp()
    app.run()

if __name__ == "__main__":
    main()