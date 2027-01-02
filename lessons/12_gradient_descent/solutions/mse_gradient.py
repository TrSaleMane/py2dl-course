def mse_gradient(A, y, w):
    residual = y - A @ w
    return -2 * A.T @ residual / len(y)
