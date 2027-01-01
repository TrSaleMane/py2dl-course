def fit(A, y):
    return np.linalg.solve(A.T @ A, A.T @ y)
