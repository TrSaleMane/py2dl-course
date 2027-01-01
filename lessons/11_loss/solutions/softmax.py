def softmax(scores):
    exps = np.exp(scores - scores.max())
    return exps / exps.sum()
