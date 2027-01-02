def descend(grad_f, x, lr, steps):
    for i in range(steps):
        x = step(x, grad_f(x), lr)
    return x
