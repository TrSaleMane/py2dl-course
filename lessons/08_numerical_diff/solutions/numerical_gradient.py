def numerical_gradient(f, x):
    grad = []
    for i in range(len(x)):
        grad.append(partial_diff(f, x, i))
    return np.array(grad)
