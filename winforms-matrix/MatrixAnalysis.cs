using System;

namespace ProjectHomework
{
    public class MatrixResult
    {
        public int Value;
        public int Row;
        public int Column;
        public int[,] Matrix;
    }

    public static class MatrixAnalysis
    {
        public static MatrixResult Transform(int[,] matrix)
        {
            if (matrix == null || matrix.GetLength(0) == 0 || matrix.GetLength(1) == 0)
                throw new ArgumentException("Matrix must not be empty.");

            int max = matrix[0, 0];
            int i_max = 0, j_max = 0;
            int rows = matrix.GetLength(0);
            int columns = matrix.GetLength(1);

            for (int i = 0; i < rows; i++)
            {
                for (int j = 0; j < columns; j++)
                {
                    if (Math.Abs((long)matrix[i, j]) > Math.Abs((long)max))
                    {
                        max = matrix[i, j];
                        i_max = i;
                        j_max = j;
                    }
                }
            }

            int[,] matrix_new = (int[,])matrix.Clone();
            for (int i = 0; i < rows; i++)
            {
                for (int j = 0; j < columns; j++)
                {
                    if (max < 0 && matrix_new[i, j] == 0)
                        matrix_new[i, j] = max;
                    else if (max >= 0 && matrix_new[i, j] < 0)
                        matrix_new[i, j] = 0;
                }
            }

            return new MatrixResult { Value = max, Row = i_max, Column = j_max, Matrix = matrix_new };
        }
    }
}
