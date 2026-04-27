from ortools.sat.python import cp_model


def build_model():
    model = cp_model.CpModel()
    x = model.NewIntVar(1, 5, "x")
    y = model.NewIntVar(1, 5, "y")
    model.Add(x + y == 6)
    model.Add(y > x)
    model.Maximize(x + y)
    return model
