
from ortools.sat.python import cp_model

def my_first_model_func():
    model = cp_model.CpModel()
    # A simple constraint problem
    a = model.NewIntVar(0, 10, 'a')
    b = model.NewIntVar(0, 10, 'b')
    model.Add(a + b < 15)
    model.Maximize(a + 2 * b)
    return model
