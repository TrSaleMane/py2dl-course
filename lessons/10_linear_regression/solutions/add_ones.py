def add_ones(X):
    A = np.ones((X.shape[0], X.shape[1] + 1))
    A[:, 1:] = X
    return A
