class Matrix:
    def __init__(self, rows: list[list[int]]) -> None:
        if rows and any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("Строки разной длины")
        self.rows = [row.copy() for row in rows]

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.rows[0]) if self.rows else 0

    def transpose(self) -> "Matrix":
        n, m = self.shape
        return Matrix([[self.rows[i][j] for i in range(n)] for j in range(m)])

    def determinant(self) -> int:
        n, m = self.shape
        if n != m or n == 0:
            raise ValueError("Определитель требует непустую квадратную матрицу")
        if n == 1:
            return self.rows[0][0]
        if n == 2:
            (a, b), (c, d) = self.rows
            return a * d - b * c
        if n == 3:
            (a, b, c), (d, e, f), (g, h, i) = self.rows
            return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
        raise NotImplementedError("Определитель реализован только до 3×3")

    def __add__(self, other: "Matrix") -> "Matrix":
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape != other.shape:
            raise ValueError("Размеры не совпадают")
        n, m = self.shape
        return Matrix([
            [self.rows[i][j] + other.rows[i][j] for j in range(m)]
            for i in range(n)
        ])

    def __matmul__(self, other: "Matrix") -> "Matrix":
        if not isinstance(other, Matrix):
            return NotImplemented
        m, n = self.shape
        n_other, k = other.shape
        if n != n_other:
            raise ValueError("Число столбцов A не равно числу строк B")
        return Matrix([
            [sum(self.rows[i][t] * other.rows[t][j] for t in range(n))
             for j in range(k)]
            for i in range(m)
        ])

    @classmethod
    def identity(cls, n: int) -> "Matrix":
        if n < 0:
            raise ValueError("Размер матрицы не может быть отрицательным")
        return cls([[1 if i == j else 0 for j in range(n)] for i in range(n)])


class SquareMatrix(Matrix):
    def __init__(self, rows: list[list[int]]) -> None:
        super().__init__(rows)
        n, m = self.shape
        if n != m:
            raise ValueError("Матрица не квадратная")

    def power(self, exp: int) -> "SquareMatrix":
        if exp < 0:
            raise ValueError("Степень не может быть отрицательной")

        result = self.identity(self.shape[0])
        for _ in range(exp):
            result = result @ self
        return SquareMatrix(result.rows)
