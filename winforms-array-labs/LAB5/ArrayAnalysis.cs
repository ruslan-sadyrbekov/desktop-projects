using System;

namespace WinFormsApp1
{
    public class ArrayResult
    {
        public int Minimum;
        public int Index;
        public int[] Values;
    }

    public static class ArrayAnalysis
    {
        public static ArrayResult Transform(int[] array)
        {
            if (array == null || array.Length == 0)
                throw new ArgumentException("Array must not be empty.");

            int min_number = array[0];
            int index = 0;
            for (int i = 1; i < array.Length; i++)
            {
                if (array[i] < min_number)
                {
                    min_number = array[i];
                    index = i;
                }
            }

            int[] array_new = (int[])array.Clone();
            for (int i = 0; i < array_new.Length; i++)
            {
                if ((long)min_number + index < 20)
                {
                    if (array_new[i] >= 0)
                        array_new[i] = i;
                }
                else if (array_new[i] < 0)
                {
                    array_new[i] += 100;
                }
            }
            return new ArrayResult { Minimum = min_number, Index = index, Values = array_new };
        }
    }
}
