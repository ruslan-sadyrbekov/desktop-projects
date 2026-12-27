using System;
using System.Linq;
using System.Windows.Forms;

namespace WinFormsApp2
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

        private static void CheckMatrix()
        {
            int[,] matrix = { { -1, 4, 0 }, { 7, -2, 6 } };
            Assert(MatrixPositive.Select(matrix).SequenceEqual(new[] { 4, 7, 6 }), "Positive filter or order incorrect.");
            Assert(matrix[0, 0] == -1 && matrix[1, 2] == 6, "Input changed.");
            Pass("row-major positive selection");

            Assert(MatrixPositive.Select(new int[,] { { -5, 0 }, { -1, -8 } }).Length == 0, "Zeros must be excluded.");
            Pass("zero and negative entries excluded");

            Assert(MatrixPositive.Select(new int[,] { { 1, 2 }, { 3, 4 } }).SequenceEqual(new[] { 1, 2, 3, 4 }), "All-positive matrix failed.");
            Pass("all positive");

            Assert(MatrixPositive.Select(new int[,] { { 8 } }).SequenceEqual(new[] { 8 }), "Single positive failed.");
            Assert(MatrixPositive.Select(new int[,] { { 0 } }).Length == 0, "Single zero failed.");
            Pass("single cell");

            bool rejected = false;
            try { MatrixPositive.Select(new int[2, 0]); }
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
                        TextBox columns = Find<TextBox>(form, "textBox1");
                        TextBox rows = Find<TextBox>(form, "textBox2");
                        TextBox output = Find<TextBox>(form, "textBox4");
                        DataGridView grid = Find<DataGridView>(form, "dataGridView1");
                        Button run = Find<Button>(form, "button1");

                        foreach (int[] shape in new[] { new[] { 3, 2 }, new[] { 2, 4 }, new[] { 1, 1 } })
                        {
                            int n = shape[0], m = shape[1];
                            columns.Text = n.ToString();
                            rows.Text = m.ToString();
                            run.PerformClick();
                            Assert(grid.RowCount == m && grid.ColumnCount == n, "Grid dimensions incorrect.");
                            int[,] matrix = new int[m, n];
                            for (int i = 0; i < m; i++)
                                for (int j = 0; j < n; j++)
                                {
                                    matrix[i, j] = Convert.ToInt32(grid.Rows[i].Cells[j].Value);
                                    Assert(matrix[i, j] >= -50 && matrix[i, j] < 50, "Generated value outside range.");
                                }
                            Assert(output.Text == string.Join(" ", MatrixPositive.Select(matrix)), "Output mismatch.");
                        }
                        string previous = output.Text;
                        rows.Text = "0";
                        run.PerformClick();
                        Assert(grid.RowCount == 1 && output.Text == previous, "Invalid dimensions changed output.");
                        Assert(Find<Label>(form, "statusLabel").Text.Contains("30"), "Missing validation message.");
                        Pass("real WinForms window, dimensions and invalid input");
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
                CheckMatrix();
                CheckWindow();
                Console.WriteLine("6/6 LAB6 checks passed.");
                Console.WriteLine("Example: [[-1,4,0],[7,-2,6]] -> [4,7,6].");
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
