using System;
using System.Drawing;
using System.Windows.Forms;

namespace WinFormsApp2
{
    public partial class Form1 : Form
    {
        readonly Random rnd = new Random();
        readonly Label status = new Label();

        public Form1()
        {
            InitializeComponent();
            Text = "LAB6 — положительные элементы";
            textBox1.Text = "5";
            textBox2.Text = "4";
            textBox4.Multiline = true;
            textBox4.Height = 190;
            textBox4.ScrollBars = ScrollBars.Vertical;
            textBox4.ReadOnly = true;
            dataGridView1.AllowUserToAddRows = false;
            dataGridView1.AllowUserToDeleteRows = false;
            dataGridView1.ReadOnly = true;
            dataGridView1.RowHeadersVisible = false;
            dataGridView1.Size = new Size(450, 360);
            status.Name = "statusLabel";
            status.Location = new Point(530, 570);
            status.Size = new Size(530, 60);
            status.Font = new Font("Segoe UI", 10F);
            Controls.Add(status);
        }

        private void button1_Click(object sender, EventArgs e)
        {
            int n, m;
            if (!int.TryParse(textBox1.Text, out n) || !int.TryParse(textBox2.Text, out m) ||
                n < 1 || m < 1 || n > 30 || m > 30)
            {
                status.Text = "Введите размеры от 1 до 30.";
                return;
            }

            int[,] matrix = new int[m, n];
            dataGridView1.Rows.Clear();
            dataGridView1.ColumnCount = n;
            dataGridView1.RowCount = m;
            foreach (DataGridViewColumn column in dataGridView1.Columns)
                column.Width = 70;

            for (int i = 0; i < m; i++)
            {
                for (int j = 0; j < n; j++)
                {
                    matrix[i, j] = rnd.Next(-50, 50);
                    dataGridView1.Rows[i].Cells[j].Value = matrix[i, j];
                }
            }

            int[] matrix_new = MatrixPositive.Select(matrix);
            textBox4.Text = string.Join(" ", matrix_new);
            status.Text = "Готово: " + m + " × " + n + ", положительных: " + matrix_new.Length + ".";
        }
    }
}
