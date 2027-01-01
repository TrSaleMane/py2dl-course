def squared_error_sum(A, y, w):
    residual = y - A @ w
    return (residual ** 2).sum()
