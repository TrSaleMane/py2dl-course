def mean_squared_error(y, y_hat):
    diff = y - y_hat
    return (diff ** 2).mean()
