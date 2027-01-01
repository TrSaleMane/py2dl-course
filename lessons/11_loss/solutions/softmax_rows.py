def softmax_rows(S):
    exps = np.exp(S - S.max(axis=1, keepdims=True))
    return exps / exps.sum(axis=1, keepdims=True)
