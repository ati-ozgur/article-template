from registry import C, F, J, V


def success():
    return J("results.json", "success.A")


def runs():
    return [J("results.json", "runs")]


def medians(method="A"):
    return C("errors.csv", "median", method=method)


def table():
    return [[a, b] for a, b in zip(C("errors.csv", "noise", method="A"), medians())]


def unsolved():
    return V("log.txt", r"without a solution: " + F)
