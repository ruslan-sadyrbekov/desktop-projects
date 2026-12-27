using System;
using System.Windows.Forms;

namespace ProjectHomework
{
    static class Checks
    {
        private static void Assert(bool condition, string message)
        {
            if (!condition)
                throw new Exception(message);
        }

        private static void Pass(string name)
        {
            Console.WriteLine("PASS - " + name);
        }

        private static void CheckMatrices()
        {
            int[,] matrix = { { -12, 0, 3 }, { 20, -8, 0 } };
            MatrixResult result = MatrixAnalysis.Transform(matrix);
            Assert(result.Value == 20 && result.Row == 1 && result.Column == 0, "Signed maximum was incorrect.");
            Assert(result.Matrix[0, 0] == 0 && result.Matrix[1, 1] == 0 && result.Matrix[1, 0] == 20, "Positive branch failed.");
            Assert(matrix[0, 0] == -12, "Input changed.");
            Pass("positive maximum after negative and input preserved");

            matrix = new int[,] { { -25, 0 }, { 15, -3 } };
            result = MatrixAnalysis.Transform(matrix);
            Assert(result.Value == -25 && result.Row == 0 && result.Column == 0, "Negative maximum was incorrect.");
            Assert(result.Matrix[0, 1] == -25 && result.Matrix[1, 0] == 15, "Negative branch failed.");
            Assert(matrix[0, 1] == 0, "Input zero changed.");
            Pass("negative maximum replaces zero");

            result = MatrixAnalysis.Transform(new int[,] { { -25, 25 }, { 0, 3 } });
            Assert(result.Value == -25 && result.Column == 0, "Tie should use first occurrence.");
            Pass("deterministic first tie");

            result = MatrixAnalysis.Transform(new int[,] { { 0, 0 }, { 0, 0 } });
            Assert(result.Value == 0 && result.Row == 0 && result.Column == 0 && result.Matrix[1, 1] == 0, "Zero matrix failed.");
            result = MatrixAnalysis.Transform(new int[,] { { int.MinValue, 0 } });
            Assert(result.Value == int.MinValue && result.Matrix[0, 1] == int.MinValue, "Absolute magnitude overflow.");
            Pass("all zeros and full integer magnitude");

            bool rejected = false;
            try { MatrixAnalysis.Transform(new int[0, 2]); }
            catch (ArgumentException) { rejected = true; }
            Assert(rejected, "Empty matrix must be rejected.");
            Pass("empty matrix rejected");
        }

        private static T Find<T>(Form form, string name) where T : Control
        {
            return (T)form.Controls.Find(name, true)[0];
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
                        Button fill = Find<Button>(form, "button1");
                        Button run = Find<Button>(form, "button2");
                        DataGridView original = Find<DataGridView>(form, "dataGridView1");
                        DataGridView output = Find<DataGridView>(form, "dataGridView2");
                        Assert(!run.Enabled, "Run before fill must be disabled.");
                        fill.PerformClick();
                        Assert(run.Enabled && original.RowCount == 6 && original.ColumnCount == 5, "Generated grid shape incorrect.");
                        int[,] input = new int[6, 5];
                        for (int i = 0; i < 6; i++)
                            for (int j = 0; j < 5; j++)
                                input[i, j] = Convert.ToInt32(original.Rows[i].Cells[j].Value);
                        MatrixResult expected = MatrixAnalysis.Transform(input);
                        run.PerformClick();
                        Assert(Find<TextBox>(form, "textBox1").Text == expected.Value.ToString(), "GUI maximum incorrect.");
                        Assert(Find<TextBox>(form, "textBox2").Text == expected.Row + ", " + expected.Column, "GUI index incorrect.");
                        Assert(output.RowCount == 6 && output.ColumnCount == 5, "Output grid shape incorrect.");
                        run.PerformClick();
                        for (int i = 0; i < 6; i++)
                            for (int j = 0; j < 5; j++)
                            {
                                Assert(Convert.ToInt32(original.Rows[i].Cells[j].Value) == input[i, j], "Original grid changed.");
                                Assert(Convert.ToInt32(output.Rows[i].Cells[j].Value) == expected.Matrix[i, j], "Output grid mismatch.");
                            }
                        Pass("real WinForms window, buttons and repeat run");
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
                CheckMatrices();
                CheckWindow();
                Console.WriteLine("6/6 checks passed.");
                Console.WriteLine("Example: [[-25,0],[15,-3]] -> signed maximum -25 at 0,0; zero becomes -25.");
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
