/*using System.IO;
using System.Collections.Generic;
using System;
using System.Linq;

namespace Laba2
{
    public static class Task
    {
        public enum Alphabets
        {
            Latin,
            Cyrillic,
            Binary
        }
        public static double EntropyOfAlphabet(Alphabets Alphabet, float errorProbability = 0)
        {
            string alphabet = "";
            string path = "";
            if (Alphabet == Alphabets.Latin)
            {
                alphabet = "qwertyuiopasdfghjklzxcvbnm";
                path = @"D:\latin.txt";
            }
            else if (Alphabet == Alphabets.Cyrillic)
            {
                path =  @"D:\cyrillic.txt";
                alphabet = "йцукенгшщзхъфывапролджэячсмитьбюё";
            }
            else if (Alphabet == Alphabets.Binary)
            {
                path = @"D:\binary.bin";
                alphabet = "01";
            }

            Dictionary<char, int> numberOfOccurrences = new Dictionary<char, int>(); //словарь для подсчета символов
            foreach (var ch in alphabet)
                numberOfOccurrences.Add(ch, 0);

            using (StreamReader sr = new StreamReader(path))
            {
                string text = sr.ReadToEnd();
                text = text.ToLower();
                foreach (var ch in text.Select((value, i) => new { i, value }))
                {
                    if (alphabet.Contains(ch.value))
                        numberOfOccurrences[ch.value]++;
                    else
                        text.Remove(ch.i);
                }

                double answer = 0;
                foreach (var ch in alphabet)
                {
                    if (numberOfOccurrences[ch] != 0)
                    {
                        double P = (double)numberOfOccurrences[ch] / (double)text.Length * (1 - errorProbability);
                        answer += P * Math.Log2(P);
                    }
                }

                return -answer;
            }

        }
    }
}*/
using System.IO;
using System.Collections.Generic;
using System;
using System.Linq;
using System.Text;

namespace Laba2
{
    public static class Task
    {
        public enum Alphabets
        {
            Latin,
            Cyrillic,
            Binary
        }

        public static double EntropyOfAlphabet(Alphabets Alphabet, float errorProbability = 0)
        {
            string alphabet = "";
            string path = "";
            if (Alphabet == Alphabets.Latin)
            {
                alphabet = "qwertyuiopasdfghjklzxcvbnm";
                path = @"D:\latin.txt";
            }
            else if (Alphabet == Alphabets.Cyrillic)
            {
                path = @"D:\cyrillic.txt";
                alphabet = "йцукенгшщзхъфывапролджэячсмитьбюё";
            }
            else if (Alphabet == Alphabets.Binary)
            {
                path = @"D:\binary.bin";
                alphabet = "01";
            }

            Dictionary<char, int> numberOfOccurrences = new Dictionary<char, int>();
            foreach (var ch in alphabet)
                numberOfOccurrences.Add(ch, 0);

            using (StreamReader sr = new StreamReader(path))
            {
                string text = sr.ReadToEnd();
                text = text.ToLower();

                // Исправленный подсчет символов
                int totalValidChars = 0;
                foreach (char ch in text)
                {
                    if (alphabet.Contains(ch))
                    {
                        numberOfOccurrences[ch]++;
                        totalValidChars++;
                    }
                }

                double answer = 0;
                if (errorProbability > 0)
                {
                    // ПРАВИЛЬНЫЙ расчет энтропии с ошибками
                    // Используем формулу: H = (1 - p_error) * H_original + p_error * log2(n-1)
                    double originalEntropy = 0;
                    foreach (var ch in alphabet)
                    {
                        if (numberOfOccurrences[ch] != 0)
                        {
                            double P = (double)numberOfOccurrences[ch] / totalValidChars;
                            originalEntropy += P * Math.Log2(P);
                        }
                    }
                    originalEntropy = -originalEntropy;
                    
                    int n = alphabet.Length;
                    if (n > 1)
                    {
                        answer = (1 - errorProbability) * originalEntropy + errorProbability * Math.Log2(n - 1);
                    }
                    else
                    {
                        answer = originalEntropy;
                    }
                }
                else
                {
                    // Энтропия без ошибок
                    foreach (var ch in alphabet)
                    {
                        if (numberOfOccurrences[ch] != 0)
                        {
                            double P = (double)numberOfOccurrences[ch] / totalValidChars;
                            answer += P * Math.Log2(P);
                        }
                    }
                    answer = -answer;
                }

                return answer;
            }
        }

        

        // ДОБАВЛЯЮ: Метод для расчета количества информации в бинарном алфавите
        public static double CalculateBinaryInformation(string text, float errorProbability = 0)
        {
            double binaryEntropy = EntropyOfAlphabet(Alphabets.Binary, errorProbability);
            int bitLength = Encoding.ASCII.GetBytes(text).Length * 8;
            return binaryEntropy * bitLength;
        }

        // ДОБАВЛЯЮ: Метод для расчета бинарной энтропии (из верхнего кода)
        private static double BinaryEntropy(double p)
        {
            if (p == 0 || p == 1) return 0;
            return -p * Log2(p) - (1 - p) * Log2(1 - p);
        }

        // ДОБАВЛЯЮ: Вспомогательный метод для логарифма по основанию 2
        private static double Log2(double x)
        {
            return Math.Log(x) / Math.Log(2);
        }

        // ДОБАВЛЯЮ: Метод для анализа с ошибками передачи (из верхнего кода)
        public static void AnalyzeWithErrors(string fullName, double latinEntropy, double cyrillicEntropy, double binaryEntropy)
        {
            byte[] asciiBytes = Encoding.ASCII.GetBytes(fullName);
            bool usesCyrillic = fullName.Any(c => "йцукенгшщзхъфывапролджэячсмитьбюё".Contains(c));
            double textEntropy = usesCyrillic ? cyrillicEntropy : latinEntropy;

            float[] errorProbabilities = { 0.1f, 0.5f, 1.0f };

            foreach (float pError in errorProbabilities)
            {
                Console.WriteLine($"\nВероятность ошибки: {pError}");

                double effectiveEntropy = 1 - BinaryEntropy(pError);
                double effectiveTextInfo = textEntropy * fullName.Length * (1 - pError);
                double effectiveBinInfo = effectiveEntropy * binaryEntropy * (asciiBytes.Length * 8);

                Console.WriteLine($"  Эффективная энтропия канала: {effectiveEntropy:F4}");
                Console.WriteLine($"  Эффективная информация (текст): {effectiveTextInfo:F4} бит");
                Console.WriteLine($"  Эффективная информация (бинарное): {effectiveBinInfo:F4} бит");

                if (pError == 0.5f)
                    Console.WriteLine($"  При p=0.5 канал максимально зашумлен");
                else if (pError == 1.0f)
                    Console.WriteLine($"  При p=1.0 информация полностью теряется");
            }
        }
    }
}
