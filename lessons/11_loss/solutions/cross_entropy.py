def cross_entropy(probs, label):
    return -np.log(probs[label])
