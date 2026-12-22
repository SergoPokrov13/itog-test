import unittest
from unittest.mock import patch

from matrix import Matrix, SquareMatrix


class MatrixTests(unittest.TestCase):
    def test_shape_and_validation(self):
        self.assertEqual(Matrix([[1, 2, 3], [4, 5, 6]]).shape, (2, 3))
        with self.assertRaises(ValueError):
            Matrix([[1, 2], [3]])

    def test_addition(self):
        a = Matrix([[1, 2], [3, 4]])
        b = Matrix([[5, 6], [7, 8]])
        self.assertEqual((a + b).rows, [[6, 8], [10, 12]])
        self.assertEqual(a.rows, [[1, 2], [3, 4]])
        with self.assertRaises(ValueError):
            a + Matrix([[1, 2, 3]])

    def test_multiplication(self):
        a = Matrix([[1, 2], [3, 4]])
        b = Matrix([[5, 6], [7, 8]])
        self.assertEqual((a @ b).rows, [[19, 22], [43, 50]])
        self.assertEqual((Matrix([[1, 2, 3]]) @ Matrix([[1], [2], [3]])).rows, [[14]])
        with self.assertRaises(ValueError):
            a @ Matrix([[1, 2, 3]])

    def test_transpose(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(a.transpose().rows, [[1, 4], [2, 5], [3, 6]])
        self.assertEqual(a.rows, [[1, 2, 3], [4, 5, 6]])

    def test_determinants(self):
        self.assertEqual(Matrix([[5]]).determinant(), 5)
        self.assertEqual(Matrix([[1, 2], [3, 4]]).determinant(), -2)
        self.assertEqual(Matrix([[1, 2, 3], [4, 5, 6], [7, 8, 10]]).determinant(), -3)
        with self.assertRaises(NotImplementedError):
            Matrix.identity(4).determinant()
        with self.assertRaises(ValueError):
            Matrix([[1, 2, 3]]).determinant()

    def test_identity(self):
        self.assertEqual(Matrix.identity(1).rows, [[1]])
        self.assertEqual(Matrix.identity(2).rows, [[1, 0], [0, 1]])
        self.assertEqual(Matrix.identity(3).rows, [[1, 0, 0], [0, 1, 0], [0, 0, 1]])

    def test_square_matrix(self):
        s = SquareMatrix([[1, 1], [1, 0]])
        self.assertIsInstance(s, Matrix)
        self.assertEqual(s.shape, (2, 2))
        self.assertFalse(hasattr(Matrix([[1]]), 'power'))
        with self.assertRaises(ValueError):
            SquareMatrix([[1, 2, 3], [4, 5, 6]])

    def test_power(self):
        s = SquareMatrix([[1, 1], [1, 0]])
        for exp, expected in enumerate([
            [[1, 0], [0, 1]], [[1, 1], [1, 0]], [[2, 1], [1, 1]], [[3, 2], [2, 1]]
        ]):
            result = s.power(exp)
            self.assertIsInstance(result, SquareMatrix)
            self.assertIsNot(result, s)
            self.assertEqual(result.rows, expected)
        self.assertEqual(s.rows, [[1, 1], [1, 0]])
        with self.assertRaises(ValueError):
            s.power(-1)

    def test_power_uses_matmul(self):
        s = SquareMatrix([[2]])
        with patch.object(Matrix, '__matmul__', lambda left, right: Matrix(
            [[left.rows[0][0] + right.rows[0][0]]]
        )):
            self.assertEqual(s.power(3).rows, [[7]])


if __name__ == '__main__':
    unittest.main()
