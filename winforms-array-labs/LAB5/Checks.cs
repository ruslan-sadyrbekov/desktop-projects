using System;
using System.Linq;
using System.Windows.Forms;

namespace WinFormsApp1
{
    static class Checks
    {
        private static void Assert(bool condition, string message)
        {
            if (!condition) throw new Exception(message);
        }

        private static void Pass(string name)
        {
            Console.WriteLine("PASS - " + name);
        }

        private static void CheckArrays()
        {
            int[] array = { -7, 4, 0, -1 };
            ArrayResult result = ArrayAnalysis.Transform(array);
            Assert(result.Minimum == -7 && result.Index == 0, "Incorrect minimum.");
            Assert(result.Values.SequenceEqual(new[] { -7, 1, 2, -1 }), "Incorrect first branch.");
            Assert(array.SequenceEqual(new[] { -7, 4, 0, -1 }), "Input changed.");
            Pass("minimum and nonnegative replacement branch");

            result = ArrayAnalysis.Transform(new[] { 30, 25, 28 });
            Assert(result.Minimum == 25 && result.Index == 1, "Positive-only minimum failed.");
            Assert(result.Values.SequenceEqual(new[] { 30, 25, 28 }), "Positive-only branch failed.");
            Pass("positive-only array");

            array = Enumerable.Repeat(5, 30).ToArray();
            array[25] = -2;
            array[26] = -1;
            result = ArrayAnalysis.Transform(array);
            Assert(result.Minimum == -2 && result.Index == 25 && result.Values[25] == 98 && result.Values[26] == 99, "Second branch failed.");
            Assert(result.Values[0] == 5 && array[25] == -2, "Unrelated values changed.");
            Pass("add 100 to negative values branch");

            result = ArrayAnalysis.Transform(new[] { -3, -3, 0 });
            Assert(result.Index == 0, "Tie should use first minimum.");
            result = ArrayAnalysis.Transform(new[] { 8 });
            Assert(result.Minimum == 8 && result.Index == 0 && result.Values[0] == 0, "Single value failed.");
            Pass("first tie and single value");

            bool rejected = false;
            try { ArrayAnalysis.Transform(new int[0]); }
            catch (ArgumentException) { rejected = true; }
            Assert(rejected, "Empty input not rejected.");
            Pass("empty input rejected");
        }

        private static T Find<T>(Form form, string name) where T : Control
        {
            return (T)form.Controls.Find(name, true)[0];
        }

        private static int[] ReadArray(TextBox box)
        {
            return box.Text.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();
        }

        private static void CheckWindow()
        {
            Exception failure = null;
            using (Form1 form = new Form1())
            {
                form.Shown += delegate
                {
                    try
                    {
                        TextBox input = Find<TextBox>(form, "textBox5");
                        TextBox first = Find<TextBox>(form, "textBox1");
                        TextBox second = Find<TextBox>(form, "textBox2");
                        Button run = Find<Button>(form, "button1");

                        foreach (int size in new[] { 7, 15 })
                        {
                            input.Text = size.ToString();
                            run.PerformClick();
                            int[] array = ReadArray(first);
                            ArrayResult expected = ArrayAnalysis.Transform(array);
                            Assert(array.Length == size && array.All(n => n >= -25 && n < 25), "Wrong generated array size or range.");
                            Assert(ReadArray(second).SequenceEqual(expected.Values), "Output mismatch.");
                            Assert(Find<TextBox>(form, "textBox3").Text == expected.Minimum.ToString(), "Displayed minimum incorrect.");
                            Assert(Find<TextBox>(form, "textBox4").Text == expected.Index.ToString(), "Displayed index incorrect.");
                        }

                        string previous = second.Text;
                        foreach (string invalid in new[] { "0", "abc", "201" })
                        {
                            input.Text = invalid;
                            run.PerformClick();
                            Assert(second.Text == previous && Find<Label>(form, "statusLabel").Text.Contains("1"), "Invalid input changed output.");
                        }
                        Pass("real WinForms window, variable size and invalid inputs");
                    }
                    catch (Exception error) { failure = error; }
                    finally { form.BeginInvoke(new MethodInvoker(form.Close)); }
                };
                Application.Run(form);
            }
            if (failure != null) throw failure;
        }

        [STAThread]
        static int Main()
        {
            try
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                CheckArrays();
                CheckWindow();
                Console.WriteLine("6/6 LAB5 checks passed.");
                Console.WriteLine("Example: [-7,4,0,-1] -> [-7,1,2,-1], min -7, index 0.");
                return 0;
            }
            catch (Exception error)
            {
                Console.Error.WriteLine(error);
                return 1;
            }
        }
    }
}
