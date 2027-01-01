def mean_cross_entropy(P, labels):
    losses = []
    for i in range(len(labels)):
        losses.append(cross_entropy(P[i], labels[i]))
    return np.array(losses).mean()
