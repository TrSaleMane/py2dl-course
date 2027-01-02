def loss_history(A, y, lr, steps):
    w = np.zeros(A.shape[1])
    losses = [((y - A @ w) ** 2).mean()]
    for i in range(steps):
        w = step(w, mse_gradient(A, y, w), lr)
        losses.append(((y - A @ w) ** 2).mean())
    return losses
