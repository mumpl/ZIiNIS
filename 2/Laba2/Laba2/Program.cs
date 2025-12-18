using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

namespace EntropyCalculator
{
    public class EntropyCalculator
    {
        private const string LATIN_ALPHABET = "abcdefghijklmnopqrstuvwxyz";
        private const string CYRILLIC_ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя";

        // Тексты, прописанные прямо в коде
        public const string RUSSIAN_TEXT = "Авчинник Елизавета Сергеевна";
        public const string ENGLISH_TEXT = "Auchynnik Lizaveta Sergeevna";

        public class CalculationResult
        {
            public double SymbolEntropy { get; set; }
            public double BinaryEntropy { get; set; }
            public Dictionary<char, double> SymbolProbabilities { get; set; }
            public Dictionary<char, int> SymbolCounts { get; set; }
            public Dictionary<char, double> BinaryProbabilities { get; set; }
            public double SymbolInformation { get; set; }
            public double BinaryInformation { get; set; }
            public double InformationWithError01 { get; set; }
            public double InformationWithError05 { get; set; }
            public double InformationWithError10 { get; set; }
            public int TextLength { get; set; }
            public int SymbolCount { get; set; }
            public int BitCount { get; set; }
            public string AnalysisText { get; set; }
            public string Language { get; set; }
        }

        public CalculationResult Calculate(string language = "russian", bool calculateBinary = false)
        {
            string text = language.ToLower() == "russian" ? RUSSIAN_TEXT : ENGLISH_TEXT;
            string alphabetType = language.ToLower() == "russian" ? "cyrillic" : "latin";

            var result = new CalculationResult
            {
                TextLength = text.Length,
                AnalysisText = text,
                Language = language
            };

            string alphabet = alphabetType.ToLower() == "latin" ? LATIN_ALPHABET : CYRILLIC_ALPHABET;

            // Расчет символьной энтропии
            var symbolResult = CalculateSymbolEntropy(text, alphabet);
            result.SymbolEntropy = symbolResult.Entropy;
            result.SymbolProbabilities = symbolResult.Probabilities;
            result.SymbolCounts = symbolResult.Counts;
            result.SymbolCount = symbolResult.TotalCount;

            // Расчет информации для символов
            result.SymbolInformation = result.SymbolCount * result.SymbolEntropy;

            // Расчет бинарной энтропии
            if (calculateBinary)
            {
                var binaryResult = CalculateBinaryEntropy(text);
                result.BinaryEntropy = binaryResult.Entropy;
                result.BinaryProbabilities = binaryResult.Probabilities;
                result.BitCount = binaryResult.TotalBits;
                result.BinaryInformation = result.BitCount * result.BinaryEntropy;

                // Расчет информации с разными вероятностями ошибки
                result.InformationWithError01 = result.BitCount * CalculateMutualInformation(result.BinaryEntropy, 0.1);
                result.InformationWithError05 = result.BitCount * CalculateMutualInformation(result.BinaryEntropy, 0.5);
                result.InformationWithError10 = result.BitCount * CalculateMutualInformation(result.BinaryEntropy, 1.0);
            }

            return result;
        }

        private (double Entropy, Dictionary<char, double> Probabilities, Dictionary<char, int> Counts, int TotalCount)
            CalculateSymbolEntropy(string text, string alphabet)
        {
            text = text.ToLower();
            var counts = new Dictionary<char, int>();
            var alphabetSet = new HashSet<char>(alphabet);

            // Подсчет символов алфавита
            foreach (char c in text)
            {
                if (alphabetSet.Contains(c))
                {
                    if (counts.ContainsKey(c))
                        counts[c]++;
                    else
                        counts[c] = 1;
                }
            }

            int total = counts.Values.Sum();
            if (total == 0)
                return (0, new Dictionary<char, double>(), counts, 0);

            var probabilities = counts.ToDictionary(
                kvp => kvp.Key,
                kvp => (double)kvp.Value / total);

            double entropy = -probabilities.Values.Where(p => p > 0)
                .Sum(p => p * Math.Log(p, 2));

            return (entropy, probabilities, counts, total);
        }

        private (double Entropy, Dictionary<char, double> Probabilities, int TotalBits)
            CalculateBinaryEntropy(string text)
        {
            byte[] bytes = Encoding.UTF8.GetBytes(text);
            var bitCounts = new Dictionary<char, int> { { '0', 0 }, { '1', 0 } };
            int totalBits = 0;

            foreach (byte b in bytes)
            {
                for (int i = 0; i < 8; i++)
                {
                    int bit = (b >> i) & 1;
                    bitCounts[bit == 1 ? '1' : '0']++;
                    totalBits++;
                }
            }

            if (totalBits == 0)
                return (0, new Dictionary<char, double>(), 0);

            var probabilities = bitCounts.ToDictionary(
                kvp => kvp.Key,
                kvp => (double)kvp.Value / totalBits);

            double entropy = -probabilities.Values.Where(p => p > 0)
                .Sum(p => p * Math.Log(p, 2));

            return (entropy, probabilities, totalBits);
        }

        private double BinaryEntropyFunction(double p)
        {
            if (p == 0 || p == 1)
                return 0;
            return -p * Math.Log(p, 2) - (1 - p) * Math.Log(1 - p, 2);
        }

        private double CalculateMutualInformation(double binaryEntropy, double pError)
        {
            if (pError == 0 || pError == 1)
                return binaryEntropy;

            double q = 0.5;
            double r = q * (1 - pError) + (1 - q) * pError;

            if (r == 0 || r == 1)
                return 0;

            double p0Given0 = (1 - pError) * q / r;
            double p0Given1 = pError * q / (1 - r);

            double hXGivenY0 = BinaryEntropyFunction(p0Given0);
            double hXGivenY1 = BinaryEntropyFunction(p0Given1);
            double hXGivenY = r * hXGivenY0 + (1 - r) * hXGivenY1;

            double mutualInfo = binaryEntropy - hXGivenY;
            return Math.Max(0, mutualInfo);
        }

        public void SaveToCsv(Dictionary<char, double> probabilities, Dictionary<char, int> counts,
            string filename = "frequencies.csv", bool isBinary = false)
        {
            using (var writer = new StreamWriter(filename, false, Encoding.UTF8))
            {
                writer.WriteLine(isBinary ? "Бит,Частота,Вероятность" : "Символ,Частота,Вероятность");

                foreach (var key in probabilities.Keys.OrderBy(k => k))
                {
                    writer.WriteLine($"{key},{counts[key]},{probabilities[key]:F4}");
                }
            }
        }

        public void PrintResults(CalculationResult result)
        {
            string languageName = result.Language.ToLower() == "russian" ? "русском" : "английском";

            Console.WriteLine($"=== РАСЧЕТ ДЛЯ ТЕКСТА НА {languageName.ToUpper()} ===");
            Console.WriteLine($"Текст: '{result.AnalysisText}'");
            Console.WriteLine($"Энтропия алфавита: {result.SymbolEntropy:F4} бит/символ");
            Console.WriteLine("Частоты символов:");

            foreach (var kvp in result.SymbolProbabilities.OrderBy(kvp => kvp.Key))
            {
                Console.WriteLine($"  '{kvp.Key}': {result.SymbolCounts[kvp.Key]} (вероятность: {kvp.Value:F4})");
            }

            SaveToCsv(result.SymbolProbabilities, result.SymbolCounts, $"frequencies_{result.Language}.csv");
            Console.WriteLine("Частоты символов сохранены в файл.");

            if (result.BinaryProbabilities != null)
            {
                Console.WriteLine($"\nЭнтропия бинарного алфавита: {result.BinaryEntropy:F4} бит/бит");
                Console.WriteLine("Частоты битов:");

                foreach (var kvp in result.BinaryProbabilities.OrderBy(kvp => kvp.Key))
                {
                    int frequency = (int)(kvp.Value * result.BitCount);
                    Console.WriteLine($"  {kvp.Key}: {frequency} (вероятность: {kvp.Value:F4})");
                }

                SaveToCsv(result.BinaryProbabilities,
                    result.BinaryProbabilities.ToDictionary(kvp => kvp.Key, kvp => (int)(kvp.Value * result.BitCount)),
                    $"binary_frequencies_{result.Language}.csv", true);
                Console.WriteLine("Частоты битов сохранены в файл.");

                Console.WriteLine($"\nОБЩАЯ ИНФОРМАЦИЯ:");
                Console.WriteLine($"Общая длина текста: {result.TextLength} символов");
                Console.WriteLine($"Количество символов (из алфавита): {result.SymbolCount}");
                Console.WriteLine($"Количество битов (UTF-8): {result.BitCount}");
                Console.WriteLine($"Количество информации (символы): {result.SymbolInformation:F4} бит");
                Console.WriteLine($"Количество информации (бинарный код): {result.BinaryInformation:F4} бит");

                Console.WriteLine($"\nИНФОРМАЦИЯ С УЧЕТОМ ОШИБОК:");
                Console.WriteLine($"С вероятностью ошибки 0.1: {result.InformationWithError01:F4} бит");
                Console.WriteLine($"С вероятностью ошибки 0.5: {result.InformationWithError05:F4} бит");
                Console.WriteLine($"С вероятностью ошибки 1.0: {result.InformationWithError10:F4} бит");

                Console.WriteLine($"\nПОЯСНЕНИЕ:");
                Console.WriteLine($"- p=0.1: Небольшой шум, информация немного уменьшается");
                Console.WriteLine($"- p=0.5: Максимальный шум, канал бесполезен (информация ≈ 0)");
                Console.WriteLine($"- p=1.0: Детерминированная инверсия, информация восстанавливается");
            }

            Console.WriteLine("=".PadRight(60, '=') + "\n");
        }
    }

    class Program
    {
        static void Main(string[] args)
        {
            var calculator = new EntropyCalculator();

            Console.WriteLine("РАСЧЕТ ЭНТРОПИИ И ИНФОРМАЦИИ");
            Console.WriteLine("ФИО на русском и английском");
            Console.WriteLine("Вероятности ошибок: 0.1, 0.5, 1.0");
            Console.WriteLine("=".PadRight(60, '=') + "\n");

            // Расчет для русского текста
            var resultRussian = calculator.Calculate("russian", true);
            calculator.PrintResults(resultRussian);

            // Расчет для английского текста
            var resultEnglish = calculator.Calculate("english", true);
            calculator.PrintResults(resultEnglish);

            // Сравнительный анализ
            Console.WriteLine("СРАВНИТЕЛЬНЫЙ АНАЛИЗ:");
            Console.WriteLine($"Русский текст '{EntropyCalculator.RUSSIAN_TEXT}':");
            Console.WriteLine($"  - Энтропия символов: {resultRussian.SymbolEntropy:F4} бит/символ");
            Console.WriteLine($"  - Энтропия битов: {resultRussian.BinaryEntropy:F4} бит/бит");
            Console.WriteLine($"  - Информация (символы): {resultRussian.SymbolInformation:F4} бит");
            Console.WriteLine($"  - Информация с p=0.5: {resultRussian.InformationWithError05:F4} бит");

            Console.WriteLine($"Английский текст '{EntropyCalculator.ENGLISH_TEXT}':");
            Console.WriteLine($"  - Энтропия символов: {resultEnglish.SymbolEntropy:F4} бит/символ");
            Console.WriteLine($"  - Энтропия битов: {resultEnglish.BinaryEntropy:F4} бит/бит");
            Console.WriteLine($"  - Информация (символы): {resultEnglish.SymbolInformation:F4} бит");
            Console.WriteLine($"  - Информация с p=0.5: {resultEnglish.InformationWithError05:F4} бит");

            // Анализ вероятностей ошибок
            Console.WriteLine($"\nАНАЛИЗ ВЕРОЯТНОСТЕЙ ОШИБОК:");
            Console.WriteLine($"p=0.5 (максимальный шум):");
            Console.WriteLine($"  - Русский текст: {resultRussian.InformationWithError05:F4} бит (шум уничтожает информацию)");
            Console.WriteLine($"  - Английский текст: {resultEnglish.InformationWithError05:F4} бит (шум уничтожает информацию)");

            Console.WriteLine($"p=1.0 (детерминированная инверсия):");
            Console.WriteLine($"  - Русский текст: {resultRussian.InformationWithError10:F4} бит (информация восстанавливается)");
            Console.WriteLine($"  - Английский текст: {resultEnglish.InformationWithError10:F4} бит (информация восстанавливается)");

            Console.WriteLine("\nНажмите любую клавишу для выхода...");
            Console.ReadKey();
        }
    }
}