using System;
using System.Collections.Generic;
using System.Linq;

class Node
{
    public char Symbol { get; set; }
    public decimal Low { get; set; }
    public decimal High { get; set; }
    public Node(char symbol, decimal low, decimal high)
    {
        Symbol = symbol;
        Low = low;
        High = high;
    }
}

class Compressor
{
    public List<Node> Nodes { get; private set; } = new();
    public List<string> Steps { get; private set; } = new();

    public void Build(string message)
    {
        Nodes.Clear();
        Steps.Clear();

        var freq = new Dictionary<char, decimal>();
        decimal step = 1m / message.Length;
        foreach (var ch in message)
            freq[ch] = freq.GetValueOrDefault(ch) + step;

        var sorted = freq.OrderBy(kv => kv.Value).ToList();

        decimal low = 0m;
        foreach (var kv in sorted)
        {
            Nodes.Add(new Node(kv.Key, low, low + kv.Value));
            low += kv.Value;
        }
    }

    public decimal Compress(string message)
    {
        decimal low = 0m, high = 1m;
        Steps.Clear();

        foreach (var ch in message)
        {
            var node = Nodes.Find(n => n.Symbol == ch);
            decimal range = high - low;
            high = low + range * node.High;
            low = low + range * node.Low;

            Steps.Add($"{low:F10} ␦ {ch}");
        }
        return low; // Возьмём нижнюю границу рабочего отрезка
    }

    public string Decompress(decimal code, int length)
    {
        string result = "";
        decimal value = code;
        Steps.Clear();

        for (int i = 0; i < length; i++)
        {
            var node = Nodes.Find(n => value >= n.Low && value < n.High);
            if (node == null) break;

            result += node.Symbol;
            decimal range = node.High - node.Low;
            value = (value - node.Low) / range;

            Steps.Add($"{value:F10} ␦ {node.Symbol}");
        }

        return result;
    }

    public void PrintScale(int width = 50)
    {
        char[] scale = new string(' ', width).ToCharArray();
        foreach (var node in Nodes)
        {
            int start = (int)(node.Low * width);
            int end = (int)(node.High * width);
            if (end >= width) end = width - 1;
            for (int i = start; i <= end; i++)
                scale[i] = node.Symbol;
        }
        Console.WriteLine(new string(scale));
    }
}

class Program
{
    static void Main()
    {
        Console.Write("Введите отдельное сообщение для сжатия: ");
        string message1 = Console.ReadLine();
        Console.Write("Введите составное сообщение (конкатенация): ");
        string message2 = Console.ReadLine();

        RunPart("Часть 1: отдельное сообщение", message1);
        RunPart("Часть 2: составное сообщение", message2);
    }

    static void RunPart(string title, string message)
    {
        Console.WriteLine($"\n=== {title} ===\n");

        var compressor = new Compressor();
        compressor.Build(message);

        Console.WriteLine("Вероятности символов:");
        foreach (var node in compressor.Nodes)
        {
            decimal p = node.High - node.Low;
            Console.WriteLine($"{node.Symbol}: p = {p:F5}");
        }

        decimal code = compressor.Compress(message);
        Console.WriteLine($"\nЗакодированное число: {code:F10}");

        string decoded = compressor.Decompress(code, message.Length);
        Console.WriteLine($"Расшифрованное сообщение: {decoded}");

        Console.WriteLine("\nШаги кодирования/декодирования:");
        foreach (var step in compressor.Steps)
            Console.WriteLine(step);

        Console.WriteLine("\nВизуализация рабочего интервала:");
        compressor.PrintScale();

        // Эффективность сжатия
        double efficiency = 100.0 * (1 - (Math.Log10((double)code + 1) / message.Length));
        Console.WriteLine($"\nЭффективность сжатия арифметическим методом: {efficiency:F2}%");
    }
}
