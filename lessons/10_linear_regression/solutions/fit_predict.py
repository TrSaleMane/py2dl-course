def fit_predict(X_train, y_train, X_new):
    w = fit(add_ones(X_train), y_train)
    return add_ones(X_new) @ w
