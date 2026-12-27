using System;
using System.Windows.Forms;

namespace ProjectHomework
{
    public partial class Form1 : Form
    {
        int[,] matrix = new int[6, 5];
        readonly Random rand = new Random();

        public Form1()
        {
            InitializeComponent();
            Text = "Matrix Homework";
            label1.Text = "Max (signed)";
            label2.Text = "Row, column";
            label1.Left = 350;
            label2.Left = 350;
            textBox1.ReadOnly = true;
            textBox2.ReadOnly = true;
            button2.Enabled = false;
            PrepareGrid(dataGridView1);
            PrepareGrid(dataGridView2);
        }

        private void PrepareGrid(DataGridView grid)
        {
            grid.AllowUserToAddRows = false;
            grid.AllowUserToDeleteRows = false;
            grid.ReadOnly = true;
            grid.ColumnCount = 5;
            grid.AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill;
            grid.RowHeadersVisible = false;
        }

        private void ShowMatrix(DataGridView grid, int[,] values)
        {
            grid.RowCount = values.GetLength(0);
            for (int i = 0; i < values.GetLength(0); i++)
            {
                for (int j = 0; j < values.GetLength(1); j++)
                {
                    grid.Rows[i].Cells[j].Value = values[i, j];
                }
            }
        }

        private void button1_Click(object sender, EventArgs e)
        {
            for (int i = 0; i < 6; i++)
            {
                for (int j = 0; j < 5; j++)
                {
                    matrix[i, j] = rand.Next(-100, 100);
                }
            }
            ShowMatrix(dataGridView1, matrix);
            dataGridView2.Rows.Clear();
            textBox1.Clear();
            textBox2.Clear();
            button2.Enabled = true;
        }

        private void label1_Click(object sender, EventArgs e)
        {
        }

        private void button2_Click(object sender, EventArgs e)
        {
            MatrixResult result = MatrixAnalysis.Transform(matrix);
            textBox1.Text = result.Value.ToString();
            textBox2.Text = result.Row + ", " + result.Column;
            ShowMatrix(dataGridView2, result.Matrix);
        }
    }
}
