def partial_diff(f, x, i):
    h = 1e-4
    x_plus = x.astype(float)
    x_minus = x.astype(float)
    x_plus[i] += h
    x_minus[i] -= h
    return (f(x_plus) - f(x_minus)) / (2 * h)
