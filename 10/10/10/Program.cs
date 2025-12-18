
using System;
using System.Diagnostics;

class Program
{
    static void Main()
    {
        Console.WriteLine("Программа сжатия методом Лемпеля-Зива (LZ77)\n");

        Console.Write("Введите текст для сжатия:\n");
        string inputText = Console.ReadLine();

        Console.Write("\nВведите размер словаря (n1): ");
        int dictionarySize = int.Parse(Console.ReadLine());

        Console.Write("Введите размер буфера (n2): ");
        int windowSize = int.Parse(Console.ReadLine());

        string mainDictionary = new string('0', dictionarySize);

        string slidingWindow = inputText.Substring(0, Math.Min(windowSize, inputText.Length));
        string afterWindow = inputText.Length > windowSize ? inputText.Substring(windowSize) : "";

        Console.WriteLine("\nСжатие:\n");

        string encoded = "";
        Stopwatch swEncode = Stopwatch.StartNew();

        while (slidingWindow.Length > 0)
        {
            var (indexStart, extLength, nextSymbol) = SearchSymbols(mainDictionary, slidingWindow);

            int total = extLength + 1;

            (mainDictionary, slidingWindow) =
                AddSymbols(total, mainDictionary, slidingWindow);
            mainDictionary = CheckBufferSize(dictionarySize, mainDictionary);

            (slidingWindow, afterWindow) =
                AddSymbols(total, slidingWindow, afterWindow);
            slidingWindow = CheckBufferSize(windowSize, slidingWindow);

            string token = $"{indexStart:D3}{extLength:D3}{nextSymbol}";
            encoded += token;

            Console.WriteLine($"{mainDictionary} |\t{slidingWindow}\t| {token}");
        }

        swEncode.Stop();

        Console.WriteLine("\nИтоговое сжатое сообщение:");
        Console.WriteLine(encoded);

        // ------------------ Распаковка ----------------------
        Console.WriteLine("\nРаспаковка\n");

        string unwrapped = "";
        mainDictionary = new string('0', dictionarySize);

        Stopwatch swDecode = Stopwatch.StartNew();

        int step = 7; // 3 цифры + 3 цифры + символ
        int tripleCount = encoded.Length / step;

        for (int i = 0; i < tripleCount; i++)
        {
            int indexStart = int.Parse(encoded.Substring(i * step, 3));
            int extLength = int.Parse(encoded.Substring(i * step + 3, 3));
            char nextSymbol = encoded[i * step + 6];

            string temp;

            if (indexStart == 0 && extLength == 0)
            {
                temp = nextSymbol.ToString();
            }
            else
            {
                int start = indexStart - 1;
                temp = mainDictionary.Substring(start, extLength) + nextSymbol;
            }

            unwrapped += temp;
            mainDictionary += temp;
            mainDictionary = CheckBufferSize(dictionarySize, mainDictionary);

            Console.WriteLine($"{indexStart:D3}{extLength:D3}{nextSymbol} |\t{mainDictionary}\t| {unwrapped}");
        }

        swDecode.Stop();

        // ----------- Итоги ------------
        Console.WriteLine("\n--- Итоги ---");
        Console.WriteLine($"Время сжатия: {swEncode.Elapsed.TotalMilliseconds:F2} мс");
        Console.WriteLine($"Время распаковки: {swDecode.Elapsed.TotalMilliseconds:F2} мс");
        Console.WriteLine($"Исходное сообщение: {inputText.Length} символов");
        Console.WriteLine($"Сжатое сообщение: {encoded.Length} символов");

        double efficiency = (double)inputText.Length / encoded.Length * 100;
        Console.WriteLine($"Эффективность: {efficiency:F2}%");
    }

    // ----------------------------------------------------------
    // -------------------- Функции LZ77 -------------------------
    // ----------------------------------------------------------

    static (string, string) AddSymbols(int amount, string buffer, string window)
    {
        amount = Math.Min(amount, window.Length);
        buffer += window.Substring(0, amount);
        window = window.Substring(amount);
        return (buffer, window);
    }

    static string CheckBufferSize(int size, string buffer)
    {
        if (buffer.Length <= size) return buffer;
        return buffer.Substring(buffer.Length - size);
    }

    static (int index, int length, char nextSymbol) SearchSymbols(string buffer, string window)
    {
        int maxLen = 0;
        int index = 0;
        char nextSymbol = window[0];

        for (int i = 0; i < buffer.Length; i++)
        {
            int length = 0;

            while (i + length < buffer.Length &&
                   length < window.Length &&
                   buffer[i + length] == window[length])
            {
                length++;
            }

            if (length > maxLen)
            {
                maxLen = length;
                index = i + 1;

                nextSymbol = length < window.Length ? window[length] : ' ';
            }
        }

        return (index, maxLen, nextSymbol);
    }
}
