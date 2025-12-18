using System;
using System.Collections.Generic;
using System.Linq;

namespace lab6
{
    class Program
    {
        static void Main(string[] args)
        {
            string Xk = "11010";
            string Xr = "10011";

            int k = 5;
            int r = 4;
            int n = k + r;

            int[] masXk = new int[k];
            StrInMas(masXk, Xk);

            int[] masXr = new int[Xr.Length];
            StrInMas(masXr, Xr);

            Console.WriteLine($"xk = {Xk}, {k}, r = {r}, n = {r + k}");
            Console.WriteLine($"Полином: {Xr} (x^4 + x + 1)");

            int[,] generationMatrix = new int[k, n];
            CreateGenerationMatrix(generationMatrix, masXr, k, n);

            /*Console.WriteLine("\nМатрица G(9,5):");
            OutMatrix(generationMatrix, k, n);*/

            CreateCanonicalMatrix(generationMatrix, k, n);

            Console.WriteLine("\nG(9,5) в каноническом виде :");
            OutMatrix(generationMatrix, k, n);

            int[,] checkMatrix = new int[n, r];
            CreateCheckMatrix(checkMatrix, generationMatrix, k, n);

            Console.WriteLine("\nМатрица H:");
            OutMatrix(checkMatrix, n, r);

            // собираем код
            int[] masXn = new int[n];
            Shift(masXn, masXk, r);

            // считаем проверочные
            int[] residue = ComputeResidueSilent(masXn, masXr);
            for (int j = 0; j < r; j++)
            {
                masXn[k + j] = residue[k + j];
            }

            Console.WriteLine("\nКодовое слово:");
            OutMass(masXn);

            // Проверяем с ошибками
            Random rnd = new Random();

            for (int errorsCount = 0; errorsCount <= 2; errorsCount++)
            {
                Console.WriteLine("\n");
                Console.WriteLine($"{errorsCount} ошибок\n");

                int[] Yn = new int[n];
                Array.Copy(masXn, Yn, n);

                var pos = new HashSet<int>();
                while (pos.Count < errorsCount)
                {
                    int p = rnd.Next(0, n);
                    pos.Add(p);
                }

                if (pos.Count != 0)
                {
                    Console.WriteLine($"Ошибки в битах: {string.Join(", ", pos.OrderBy(x => x))}");
                }

                int[] En = new int[n];
                foreach (var p in pos)
                {
                    En[p] = 1;
                    Yn[p] = (Yn[p] + 1) % 2;
                }

                Console.Write("Получено: ");
                OutMassInline(Yn);

                // синдром
                int[] YnCopy = new int[n];
                Array.Copy(Yn, YnCopy, n);
                int[] residueYn = ComputeResidueSilent(YnCopy, masXr);

                int[] syndrome = new int[r];
                int kLocal = k;
                for (int j = 0; j < r; j++)
                    syndrome[j] = residueYn[kLocal + j];

                Console.Write("\nСиндром S: ");
                OutMassInline(syndrome);
                Console.WriteLine();

                // разбор синдрома
                int matchIndex = -1;
                for (int i = 0; i < n; i++)
                {
                    int match = 0;
                    for (int j = 0; j < r; j++)
                        if (checkMatrix[i, j] == syndrome[j]) match++;
                    if (match == r)
                    {
                        matchIndex = i;
                        break;
                    }
                }

                if (matchIndex == -1)
                {
                    if (errorsCount == 0 && syndrome.All(b => b == 0))
                    {
                        Console.WriteLine("S = 0 => ошибок нет");
                    }
                    else
                    {
                        Console.WriteLine("Найдено больше одной ошибки");
                        Console.WriteLine("Исправить можно только одну");
                    }
                }
                else
                {
                    Console.WriteLine($"Ошибка в бите: {matchIndex}");

                    int[] E_found = new int[n];
                    E_found[matchIndex] = 1;
                    Console.Write("Вектор ошибки En: ");
                    OutMassInline(E_found);

                    int[] corrected = new int[n];
                    Array.Copy(Yn, corrected, n);
                    corrected[matchIndex] = (corrected[matchIndex] + 1) % 2;
                    Console.Write("\nПосле исправления: ");
                    OutMassInline(corrected);
                    Console.WriteLine();

                    bool success = corrected.SequenceEqual(masXn);
                    Console.WriteLine(success ? "Всё исправлено" : "Исправление не удалось");
                }
            }
        }

        // Остальные методы без изменений
        public static int[] ComputeResidueSilent(int[] masXn, int[] masXr)
        {
            int n = masXn.Length;
            int m = masXr.Length;
            int end = n - m + 1;
            int[] work = new int[n];
            Array.Copy(masXn, work, n);

            for (int i = 0; i < end; i++)
            {
                if (work[i] == 1)
                {
                    for (int j = 0; j < m; j++)
                    {
                        work[i + j] = (work[i + j] + masXr[j]) % 2;
                    }
                }
            }

            return work;
        }

        public static int[] AddingMasMod2(int[] mas1, int[] mas2, int pos)
        {
            int end = pos + mas2.Length;

            for (int i = pos; i < end; i++)
            {
                mas1[i] = (mas1[i] + mas2[i - pos]) % 2;
            }
            return mas1;
        }

        public static int[] Shift(int[] shiftMas, int[] mas, int r)
        {
            for (int i = 0; i < mas.Length; i++)
            {
                shiftMas[i] = mas[i];
            }
            return shiftMas;
        }

        public static int[] StrInMas(int[] mas, string str)
        {
            for (int i = 0; i < str.Length; i++)
            {
                if (str[i] == '1')
                    mas[i] = 1;
                else mas[i] = 0;
            }
            return mas;
        }

        static int[,] CreateGenerationMatrix(int[,] generationMatrix, int[] mas, int k, int n)
        {
            for (int i = 0; i < n; i++)
            {
                if (i < mas.Length)
                {
                    generationMatrix[0, i] = mas[i];
                }
                else
                {
                    generationMatrix[0, i] = 0;
                }
            }

            for (int i = 1; i < k; i++)
            {
                for (int j = 0; j < n - 1; j++)
                {
                    generationMatrix[i, j + 1] = generationMatrix[i - 1, j];
                }
                generationMatrix[i, 0] = generationMatrix[i - 1, n - 1];
            }

            return generationMatrix;
        }

        static int[,] CreateCanonicalMatrix(int[,] generationMatrix, int k, int n)
        {
            for (int i = 0; i < k; i++)
            {
                int i2 = i + 1;
                for (int j = i + 1; j < k; j++)
                {
                    if (generationMatrix[i, j] == 1)
                    {
                        for (; i2 < k; i2++)
                        {
                            bool repeat = false;
                            if (generationMatrix[i2, j] == 1)
                            {
                                for (int j2 = j - 1; j2 > 0; j2--)
                                {
                                    if (generationMatrix[i2, j2] == 1)
                                    {
                                        repeat = true;
                                    }
                                }
                                if (repeat)
                                    continue;
                                //Console.WriteLine(i + " " + i2);
                                AddingLinesMatrixMod2(generationMatrix, i, i2, n);
                                i2++;
                                break;
                            }
                        }
                    }
                }
            }

            return generationMatrix;
        }

        static int[,] CreateCheckMatrix(int[,] checkMatrix, int[,] generationMatrix, int k, int n)
        {
            int r = n - k;

            for (int i = 0; i < k; i++)
            {
                for (int j = 0; j < r; j++)
                {
                    checkMatrix[i, j] = generationMatrix[i, k + j];
                }
            }

            for (int i = k; i < n; i++)
            {
                for (int j = 0; j < r; j++)
                {
                    if (j == i - k)
                    {
                        checkMatrix[i, j] = 1;
                    }
                    else
                    {
                        checkMatrix[i, j] = 0;
                    }
                }
            }

            return checkMatrix;
        }

        public static int[,] AddingLinesMatrixMod2(int[,] matrix, int str1, int str2, int lengthString)
        {
            for (int i = 0; i < lengthString; i++)
            {
                matrix[str1, i] = (matrix[str1, i] + matrix[str2, i]) % 2;
            }
            return matrix;
        }

        public static void OutMatrix(int[,] matrix, int k, int n)
        {
            for (int i = 0; i < k; i++)
            {
                for (int j = 0; j < n; j++)
                {
                    Console.Write(matrix[i, j]);
                }
                Console.WriteLine();
            }
        }

        public static void OutMass(int[] mas)
        {
            for (int i = 0; i < mas.Length; i++)
            {
                Console.Write(mas[i]);
            }

        }

        public static void OutMassInline(int[] mas)
        {
            for (int i = 0; i < mas.Length; i++)
            {
                Console.Write(mas[i]);
            }
            Console.Write("  ");
        }
    }
}