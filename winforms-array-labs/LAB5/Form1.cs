using System;
using System.Drawing;
using System.Windows.Forms;

namespace WinFormsApp1
{
    public partial class Form1 : Form
    {
        readonly Random rand = new Random();
        readonly Label status = new Label();

        public Form1()
        {
            InitializeComponent();
            Text = "LAB5 — массив";
            textBox5.Text = "12";
            textBox1.Multiline = true;
            textBox2.Multiline = true;
            textBox1.Height = 170;
            textBox2.Height = 170;
            textBox1.ScrollBars = ScrollBars.Vertical;
            textBox2.ScrollBars = ScrollBars.Vertical;
            foreach (TextBox box in new[] { textBox1, textBox2, textBox3, textBox4 })
                box.ReadOnly = true;
            status.Name = "statusLabel";
            status.Location = new Point(15, 520);
            status.Size = new Size(950, 42);
            status.Font = new Font("Segoe UI", 10F);
            Controls.Add(status);
        }

        private void textBox5_TextChanged(object sender, EventArgs e)
        {
        }

        private void button1_Click(object sender, EventArgs e)
        {
            int user_number;
            if (!int.TryParse(textBox5.Text, out user_number) || user_number < 1 || user_number > 200)
            {
                status.Text = "Введите целое число от 1 до 200.";
                return;
            }

            int[] array = new int[user_number];
            for (int i = 0; i < array.Length; i++)
                array[i] = rand.Next(-25, 25);

            ArrayResult result = ArrayAnalysis.Transform(array);
            textBox1.Text = string.Join(" ", array);
            textBox2.Text = string.Join(" ", result.Values);
            textBox3.Text = result.Minimum.ToString();
            textBox4.Text = result.Index.ToString();
            status.Text = "Готово: " + array.Length + " элементов. Индекс начинается с 0.";
        }
    }
}
