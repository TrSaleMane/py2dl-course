def gradient_matches(f, x, grad):
    diff = np.abs(numerical_gradient(f, x) - grad)
    return diff.max() < 1e-5
