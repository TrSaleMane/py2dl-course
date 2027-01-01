def r2_score(y, y_hat):
    error = ((y - y_hat) ** 2).sum()
    baseline = ((y - y.mean()) ** 2).sum()
    return 1 - error / baseline
