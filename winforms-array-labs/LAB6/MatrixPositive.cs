using System;
using System.Collections.Generic;

namespace WinFormsApp2
{
    public static class MatrixPositive
    {
        public static int[] Select(int[,] matrix)
        {
            if (matrix == null || matrix.GetLength(0) == 0 || matrix.GetLength(1) == 0)
                throw new ArgumentException("Matrix must not be empty.");

            List<int> matrix_new = new List<int>();
            for (int i = 0; i < matrix.GetLength(0); i++)
            {
                for (int j = 0; j < matrix.GetLength(1); j++)
                {
                    if (matrix[i, j] > 0)
                        matrix_new.Add(matrix[i, j]);
                }
            }
            return matrix_new.ToArray();
        }
    }
}
