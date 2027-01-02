def fit_gd(A, y, lr, steps):
    w = np.zeros(A.shape[1])
    for i in range(steps):
        w = step(w, mse_gradient(A, y, w), lr)
    return w
