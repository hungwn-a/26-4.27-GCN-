
from ortools.sat.python import cp_model

def build_railway_scheduling_group_1():
    """Rebuilds the model from RailwayScheduling_Group_1.lp."""
    model = cp_model.CpModel()

    # --- Define variables ---
    # We need to define a reasonable upper bound for time variables.
    # From constraints like R238, t[A,5] <= 137, so 500 is a safe upper bound.
    time_ub = 500
    trains = ['A', 'B', 'C', 'D']
    stops = range(7)

    # Time variables t[train, stop]
    t = {
        (train, stop): model.NewIntVar(0, time_ub, f't[{train},{stop}]')
        for train in trains
        for stop in stops
    }

    # Final time variables tf[train]
    tf = {
        train: model.NewIntVar(0, time_ub, f'tf[{train}]')
        for train in trains
    }

    # Binary variables for disjunctive constraints
    # y_block[train1, train2, variant]
    y = {}
    # x_block[train1, train2]
    x = {}
    
    all_train_pairs = [('A', 'B'), ('A', 'C'), ('A', 'D'), ('B', 'C'), ('B', 'D'), ('C', 'D')]
    blocks = [0, 1, 2, 3, 4, 5, 6]

    for block in blocks:
        for tr1, tr2 in all_train_pairs:
            x[(block, tr1, tr2)] = model.NewBoolVar(f'x_{block}[{tr1},{tr2}]')
            for variant in range(2):
                y[(block, tr1, tr2, variant)] = model.NewBoolVar(f'y_{block}[{tr1},{tr2},{variant}]')

    # Binary variables for maintenance
    maintenance_flag = {
        train: model.NewBoolVar(f'maintenance_flag[{train}]')
        for train in trains
    }

    # --- Define Constraints ---
    # R0-R6: Train A sequence
    model.Add(t[('A', 1)] - t[('A', 0)] >= 2)
    model.Add(t[('A', 2)] - t[('A', 1)] >= 4)
    model.Add(t[('A', 3)] - t[('A', 2)] >= 2)
    model.Add(t[('A', 4)] - t[('A', 3)] >= 3)
    model.Add(t[('A', 5)] - t[('A', 4)] >= 2)
    model.Add(t[('A', 6)] - t[('A', 5)] >= 3)
    model.Add(tf['A'] - t[('A', 6)] >= 2)

    # R7-R13: Train B sequence
    model.Add(t[('B', 1)] - t[('B', 0)] >= 2)
    model.Add(t[('B', 2)] - t[('B', 1)] >= 4)
    model.Add(t[('B', 3)] - t[('B', 2)] >= 2)
    model.Add(t[('B', 4)] - t[('B', 3)] >= 3)
    model.Add(t[('B', 5)] - t[('B', 4)] >= 2)
    model.Add(t[('B', 6)] - t[('B', 5)] >= 3)
    model.Add(tf['B'] - t[('B', 6)] >= 2)

    # R14-R20: Train C sequence (reversed)
    model.Add(t[('C', 5)] - t[('C', 6)] >= 2)
    model.Add(t[('C', 4)] - t[('C', 5)] >= 3)
    model.Add(t[('C', 3)] - t[('C', 4)] >= 2)
    model.Add(t[('C', 2)] - t[('C', 3)] >= 3)
    model.Add(t[('C', 1)] - t[('C', 2)] >= 2)
    model.Add(t[('C', 0)] - t[('C', 1)] >= 4)
    model.Add(tf['C'] - t[('C', 0)] >= 2)

    # R21-R27: Train D sequence (reversed)
    model.Add(t[('D', 5)] - t[('D', 6)] >= 2)
    model.Add(t[('D', 4)] - t[('D', 5)] >= 3)
    model.Add(t[('D', 3)] - t[('D', 4)] >= 2)
    model.Add(t[('D', 2)] - t[('D', 3)] >= 3)
    model.Add(t[('D', 1)] - t[('D', 2)] >= 2)
    model.Add(t[('D', 0)] - t[('D', 1)] >= 4)
    model.Add(tf['D'] - t[('D', 0)] >= 2)

    # Disjunctive constraints (Big-M formulation)
    M = 72
    # Block 0
    model.Add(t[('B', 0)] - t[('A', 1)] - M * y[(0, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 0)] - t[('B', 1)] - M * y[(0, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 1)] - t[('A', 0)] - M * x[(0, 'A', 'B')] >= -M)
    model.Add(t[('A', 1)] - t[('B', 0)] - M * x[(0, 'A', 'B')] >= -M)
    model.Add(y[(0, 'A', 'B', 0)] + y[(0, 'A', 'B', 1)] + x[(0, 'A', 'B')] == 1)

    model.Add(t[('C', 0)] - t[('A', 1)] - M * y[(0, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 0)] - tf['C'] - M * y[(0, 'A', 'C', 1)] >= -M)
    model.Add(tf['C'] - t[('A', 0)] - M * x[(0, 'A', 'C')] >= -M)
    model.Add(t[('A', 1)] - t[('C', 0)] - M * x[(0, 'A', 'C')] >= -M)
    model.Add(y[(0, 'A', 'C', 0)] + y[(0, 'A', 'C', 1)] + x[(0, 'A', 'C')] == 1)

    model.Add(t[('D', 0)] - t[('A', 1)] - M * y[(0, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 0)] - tf['D'] - M * y[(0, 'A', 'D', 1)] >= -M)
    model.Add(tf['D'] - t[('A', 0)] - M * x[(0, 'A', 'D')] >= -M)
    model.Add(t[('A', 1)] - t[('D', 0)] - M * x[(0, 'A', 'D')] >= -M)
    model.Add(y[(0, 'A', 'D', 0)] + y[(0, 'A', 'D', 1)] + x[(0, 'A', 'D')] == 1)

    model.Add(t[('C', 0)] - t[('B', 1)] - M * y[(0, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 0)] - tf['C'] - M * y[(0, 'B', 'C', 1)] >= -M)
    model.Add(tf['C'] - t[('B', 0)] - M * x[(0, 'B', 'C')] >= -M)
    model.Add(t[('B', 1)] - t[('C', 0)] - M * x[(0, 'B', 'C')] >= -M)
    model.Add(y[(0, 'B', 'C', 0)] + y[(0, 'B', 'C', 1)] + x[(0, 'B', 'C')] == 1)

    model.Add(t[('D', 0)] - t[('B', 1)] - M * y[(0, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 0)] - tf['D'] - M * y[(0, 'B', 'D', 1)] >= -M)
    model.Add(tf['D'] - t[('B', 0)] - M * x[(0, 'B', 'D')] >= -M)
    model.Add(t[('B', 1)] - t[('D', 0)] - M * x[(0, 'B', 'D')] >= -M)
    model.Add(y[(0, 'B', 'D', 0)] + y[(0, 'B', 'D', 1)] + x[(0, 'B', 'D')] == 1)

    model.Add(tf['C'] - t[('D', 0)] - M * y[(0, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 0)] - tf['D'] - M * y[(0, 'C', 'D', 1)] >= -M)
    model.Add(tf['D'] - t[('C', 0)] - M * x[(0, 'C', 'D')] >= -M)
    model.Add(tf['C'] - t[('D', 0)] - M * x[(0, 'C', 'D')] >= -M) # Note: R56 is slightly different
    model.Add(y[(0, 'C', 'D', 0)] + y[(0, 'C', 'D', 1)] + x[(0, 'C', 'D')] == 1)

    # Block 2
    model.Add(t[('B', 2)] - t[('A', 3)] - M * y[(2, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 2)] - t[('B', 3)] - M * y[(2, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 3)] - t[('A', 2)] - M * x[(2, 'A', 'B')] >= -M)
    model.Add(t[('A', 3)] - t[('B', 2)] - M * x[(2, 'A', 'B')] >= -M)
    model.Add(y[(2, 'A', 'B', 0)] + y[(2, 'A', 'B', 1)] + x[(2, 'A', 'B')] == 1)

    model.Add(t[('C', 2)] - t[('A', 3)] - M * y[(2, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 2)] - t[('C', 1)] - M * y[(2, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 1)] - t[('A', 2)] - M * x[(2, 'A', 'C')] >= -M)
    model.Add(t[('A', 3)] - t[('C', 2)] - M * x[(2, 'A', 'C')] >= -M)
    model.Add(y[(2, 'A', 'C', 0)] + y[(2, 'A', 'C', 1)] + x[(2, 'A', 'C')] == 1)

    model.Add(t[('D', 2)] - t[('A', 3)] - M * y[(2, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 2)] - t[('D', 1)] - M * y[(2, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 1)] - t[('A', 2)] - M * x[(2, 'A', 'D')] >= -M)
    model.Add(t[('A', 3)] - t[('D', 2)] - M * x[(2, 'A', 'D')] >= -M)
    model.Add(y[(2, 'A', 'D', 0)] + y[(2, 'A', 'D', 1)] + x[(2, 'A', 'D')] == 1)

    model.Add(t[('C', 2)] - t[('B', 3)] - M * y[(2, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 2)] - t[('C', 1)] - M * y[(2, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 1)] - t[('B', 2)] - M * x[(2, 'B', 'C')] >= -M)
    model.Add(t[('B', 3)] - t[('C', 2)] - M * x[(2, 'B', 'C')] >= -M)
    model.Add(y[(2, 'B', 'C', 0)] + y[(2, 'B', 'C', 1)] + x[(2, 'B', 'C')] == 1)

    model.Add(t[('D', 2)] - t[('B', 3)] - M * y[(2, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 2)] - t[('D', 1)] - M * y[(2, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 1)] - t[('B', 2)] - M * x[(2, 'B', 'D')] >= -M)
    model.Add(t[('B', 3)] - t[('D', 2)] - M * x[(2, 'B', 'D')] >= -M)
    model.Add(y[(2, 'B', 'D', 0)] + y[(2, 'B', 'D', 1)] + x[(2, 'B', 'D')] == 1)

    model.Add(t[('D', 2)] - t[('C', 1)] - M * y[(2, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 2)] - t[('D', 1)] - M * y[(2, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 1)] - t[('C', 2)] - M * x[(2, 'C', 'D')] >= -M)
    model.Add(t[('C', 1)] - t[('D', 2)] - M * x[(2, 'C', 'D')] >= -M)
    model.Add(y[(2, 'C', 'D', 0)] + y[(2, 'C', 'D', 1)] + x[(2, 'C', 'D')] == 1)

    # Block 4
    model.Add(t[('B', 4)] - t[('A', 5)] - M * y[(4, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 4)] - t[('B', 5)] - M * y[(4, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 5)] - t[('A', 4)] - M * x[(4, 'A', 'B')] >= -M)
    model.Add(t[('A', 5)] - t[('B', 4)] - M * x[(4, 'A', 'B')] >= -M)
    model.Add(y[(4, 'A', 'B', 0)] + y[(4, 'A', 'B', 1)] + x[(4, 'A', 'B')] == 1)

    model.Add(t[('C', 4)] - t[('A', 5)] - M * y[(4, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 4)] - t[('C', 3)] - M * y[(4, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 3)] - t[('A', 4)] - M * x[(4, 'A', 'C')] >= -M)
    model.Add(t[('A', 5)] - t[('C', 4)] - M * x[(4, 'A', 'C')] >= -M)
    model.Add(y[(4, 'A', 'C', 0)] + y[(4, 'A', 'C', 1)] + x[(4, 'A', 'C')] == 1)

    model.Add(t[('D', 4)] - t[('A', 5)] - M * y[(4, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 4)] - t[('D', 3)] - M * y[(4, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 3)] - t[('A', 4)] - M * x[(4, 'A', 'D')] >= -M)
    model.Add(t[('A', 5)] - t[('D', 4)] - M * x[(4, 'A', 'D')] >= -M)
    model.Add(y[(4, 'A', 'D', 0)] + y[(4, 'A', 'D', 1)] + x[(4, 'A', 'D')] == 1)

    model.Add(t[('C', 4)] - t[('B', 5)] - M * y[(4, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 4)] - t[('C', 3)] - M * y[(4, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 3)] - t[('B', 4)] - M * x[(4, 'B', 'C')] >= -M)
    model.Add(t[('B', 5)] - t[('C', 4)] - M * x[(4, 'B', 'C')] >= -M)
    model.Add(y[(4, 'B', 'C', 0)] + y[(4, 'B', 'C', 1)] + x[(4, 'B', 'C')] == 1)

    model.Add(t[('D', 4)] - t[('B', 5)] - M * y[(4, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 4)] - t[('D', 3)] - M * y[(4, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 3)] - t[('B', 4)] - M * x[(4, 'B', 'D')] >= -M)
    model.Add(t[('B', 5)] - t[('D', 4)] - M * x[(4, 'B', 'D')] >= -M)
    model.Add(y[(4, 'B', 'D', 0)] + y[(4, 'B', 'D', 1)] + x[(4, 'B', 'D')] == 1)

    model.Add(t[('D', 4)] - t[('C', 3)] - M * y[(4, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 4)] - t[('D', 3)] - M * y[(4, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 3)] - t[('C', 4)] - M * x[(4, 'C', 'D')] >= -M)
    model.Add(t[('C', 3)] - t[('D', 4)] - M * x[(4, 'C', 'D')] >= -M)
    model.Add(y[(4, 'C', 'D', 0)] + y[(4, 'C', 'D', 1)] + x[(4, 'C', 'D')] == 1)

    # Block 6
    model.Add(tf['A'] - t[('B', 6)] - M * y[(6, 'A', 'B', 0)] >= -M)
    model.Add(tf['B'] - t[('A', 6)] - M * y[(6, 'A', 'B', 1)] >= -M)
    model.Add(tf['B'] - t[('A', 6)] - M * x[(6, 'A', 'B')] >= -M)
    model.Add(tf['A'] - t[('B', 6)] - M * x[(6, 'A', 'B')] >= -M)
    model.Add(y[(6, 'A', 'B', 0)] + y[(6, 'A', 'B', 1)] + x[(6, 'A', 'B')] == 1)

    model.Add(tf['A'] - t[('C', 6)] - M * y[(6, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 6)] - t[('C', 5)] - M * y[(6, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 5)] - t[('A', 6)] - M * x[(6, 'A', 'C')] >= -M)
    model.Add(tf['A'] - t[('C', 6)] - M * x[(6, 'A', 'C')] >= -M)
    model.Add(y[(6, 'A', 'C', 0)] + y[(6, 'A', 'C', 1)] + x[(6, 'A', 'C')] == 1)

    model.Add(tf['A'] - t[('D', 6)] - M * y[(6, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 6)] - t[('D', 5)] - M * y[(6, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 5)] - t[('A', 6)] - M * x[(6, 'A', 'D')] >= -M)
    model.Add(tf['A'] - t[('D', 6)] - M * x[(6, 'A', 'D')] >= -M)
    model.Add(y[(6, 'A', 'D', 0)] + y[(6, 'A', 'D', 1)] + x[(6, 'A', 'D')] == 1)

    model.Add(tf['B'] - t[('C', 6)] - M * y[(6, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 6)] - t[('C', 5)] - M * y[(6, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 5)] - t[('B', 6)] - M * x[(6, 'B', 'C')] >= -M)
    model.Add(tf['B'] - t[('C', 6)] - M * x[(6, 'B', 'C')] >= -M)
    model.Add(y[(6, 'B', 'C', 0)] + y[(6, 'B', 'C', 1)] + x[(6, 'B', 'C')] == 1)

    model.Add(tf['B'] - t[('D', 6)] - M * y[(6, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 6)] - t[('D', 5)] - M * y[(6, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 5)] - t[('B', 6)] - M * x[(6, 'B', 'D')] >= -M)
    model.Add(tf['B'] - t[('D', 6)] - M * x[(6, 'B', 'D')] >= -M)
    model.Add(y[(6, 'B', 'D', 0)] + y[(6, 'B', 'D', 1)] + x[(6, 'B', 'D')] == 1)

    model.Add(t[('D', 6)] - t[('C', 5)] - M * y[(6, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 6)] - t[('D', 5)] - M * y[(6, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 5)] - t[('C', 6)] - M * x[(6, 'C', 'D')] >= -M)
    model.Add(t[('D', 6)] - t[('C', 5)] - M * x[(6, 'C', 'D')] >= -M)
    model.Add(y[(6, 'C', 'D', 0)] + y[(6, 'C', 'D', 1)] + x[(6, 'C', 'D')] == 1)

    # Block 1
    model.Add(t[('B', 1)] - t[('A', 2)] - M * y[(1, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 1)] - t[('B', 2)] - M * y[(1, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 2)] - t[('A', 1)] - M * x[(1, 'A', 'B')] >= -M)
    model.Add(t[('A', 2)] - t[('B', 1)] - M * x[(1, 'A', 'B')] >= -M)
    model.Add(y[(1, 'A', 'B', 0)] + y[(1, 'A', 'B', 1)] + x[(1, 'A', 'B')] == 1)

    model.Add(t[('C', 1)] - t[('A', 2)] - M * y[(1, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 1)] - t[('C', 0)] - M * y[(1, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 0)] - t[('A', 1)] - M * x[(1, 'A', 'C')] >= -M)
    model.Add(t[('A', 2)] - t[('C', 1)] - M * x[(1, 'A', 'C')] >= -M)
    model.Add(y[(1, 'A', 'C', 0)] + y[(1, 'A', 'C', 1)] + x[(1, 'A', 'C')] == 1)

    model.Add(t[('D', 1)] - t[('A', 2)] - M * y[(1, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 1)] - t[('D', 0)] - M * y[(1, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 0)] - t[('A', 1)] - M * x[(1, 'A', 'D')] >= -M)
    model.Add(t[('A', 2)] - t[('D', 1)] - M * x[(1, 'A', 'D')] >= -M)
    model.Add(y[(1, 'A', 'D', 0)] + y[(1, 'A', 'D', 1)] + x[(1, 'A', 'D')] == 1)

    model.Add(t[('C', 1)] - t[('B', 2)] - M * y[(1, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 1)] - t[('C', 0)] - M * y[(1, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 0)] - t[('B', 1)] - M * x[(1, 'B', 'C')] >= -M)
    model.Add(t[('B', 2)] - t[('C', 1)] - M * x[(1, 'B', 'C')] >= -M)
    model.Add(y[(1, 'B', 'C', 0)] + y[(1, 'B', 'C', 1)] + x[(1, 'B', 'C')] == 1)

    model.Add(t[('D', 1)] - t[('B', 2)] - M * y[(1, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 1)] - t[('D', 0)] - M * y[(1, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 0)] - t[('B', 1)] - M * x[(1, 'B', 'D')] >= -M)
    model.Add(t[('B', 2)] - t[('D', 1)] - M * x[(1, 'B', 'D')] >= -M)
    model.Add(y[(1, 'B', 'D', 0)] + y[(1, 'B', 'D', 1)] + x[(1, 'B', 'D')] == 1)

    model.Add(t[('D', 1)] - t[('C', 0)] - M * y[(1, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 1)] - t[('D', 0)] - M * y[(1, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 0)] - t[('C', 1)] - M * x[(1, 'C', 'D')] >= -M)
    model.Add(t[('C', 0)] - t[('D', 1)] - M * x[(1, 'C', 'D')] >= -M)
    model.Add(y[(1, 'C', 'D', 0)] + y[(1, 'C', 'D', 1)] + x[(1, 'C', 'D')] == 1)

    # Block 3
    model.Add(t[('B', 3)] - t[('A', 4)] - M * y[(3, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 3)] - t[('B', 4)] - M * y[(3, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 4)] - t[('A', 3)] - M * x[(3, 'A', 'B')] >= -M)
    model.Add(t[('A', 4)] - t[('B', 3)] - M * x[(3, 'A', 'B')] >= -M)
    model.Add(y[(3, 'A', 'B', 0)] + y[(3, 'A', 'B', 1)] + x[(3, 'A', 'B')] == 1)

    model.Add(t[('C', 3)] - t[('A', 4)] - M * y[(3, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 3)] - t[('C', 2)] - M * y[(3, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 2)] - t[('A', 3)] - M * x[(3, 'A', 'C')] >= -M)
    model.Add(t[('A', 4)] - t[('C', 3)] - M * x[(3, 'A', 'C')] >= -M)
    model.Add(y[(3, 'A', 'C', 0)] + y[(3, 'A', 'C', 1)] + x[(3, 'A', 'C')] == 1)

    model.Add(t[('D', 3)] - t[('A', 4)] - M * y[(3, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 3)] - t[('D', 2)] - M * y[(3, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 2)] - t[('A', 3)] - M * x[(3, 'A', 'D')] >= -M)
    model.Add(t[('A', 4)] - t[('D', 3)] - M * x[(3, 'A', 'D')] >= -M)
    model.Add(y[(3, 'A', 'D', 0)] + y[(3, 'A', 'D', 1)] + x[(3, 'A', 'D')] == 1)

    model.Add(t[('C', 3)] - t[('B', 4)] - M * y[(3, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 3)] - t[('C', 2)] - M * y[(3, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 2)] - t[('B', 3)] - M * x[(3, 'B', 'C')] >= -M)
    model.Add(t[('B', 4)] - t[('C', 3)] - M * x[(3, 'B', 'C')] >= -M)
    model.Add(y[(3, 'B', 'C', 0)] + y[(3, 'B', 'C', 1)] + x[(3, 'B', 'C')] == 1)

    model.Add(t[('D', 3)] - t[('B', 4)] - M * y[(3, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 3)] - t[('D', 2)] - M * y[(3, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 2)] - t[('B', 3)] - M * x[(3, 'B', 'D')] >= -M)
    model.Add(t[('B', 4)] - t[('D', 3)] - M * x[(3, 'B', 'D')] >= -M)
    model.Add(y[(3, 'B', 'D', 0)] + y[(3, 'B', 'D', 1)] + x[(3, 'B', 'D')] == 1)

    model.Add(t[('D', 3)] - t[('C', 2)] - M * y[(3, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 3)] - t[('D', 2)] - M * y[(3, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 2)] - t[('C', 3)] - M * x[(3, 'C', 'D')] >= -M)
    model.Add(t[('C', 2)] - t[('D', 3)] - M * x[(3, 'C', 'D')] >= -M)
    model.Add(y[(3, 'C', 'D', 0)] + y[(3, 'C', 'D', 1)] + x[(3, 'C', 'D')] == 1)

    # Block 5
    model.Add(t[('B', 5)] - t[('A', 6)] - M * y[(5, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 5)] - t[('B', 6)] - M * y[(5, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 6)] - t[('A', 5)] - M * x[(5, 'A', 'B')] >= -M)
    model.Add(t[('A', 6)] - t[('B', 5)] - M * x[(5, 'A', 'B')] >= -M)
    model.Add(y[(5, 'A', 'B', 0)] + y[(5, 'A', 'B', 1)] + x[(5, 'A', 'B')] == 1)

    model.Add(t[('C', 5)] - t[('A', 6)] - M * y[(5, 'A', 'C', 0)] >= -M)
    model.Add(t[('A', 5)] - t[('C', 4)] - M * y[(5, 'A', 'C', 1)] >= -M)
    model.Add(t[('C', 4)] - t[('A', 5)] - M * x[(5, 'A', 'C')] >= -M)
    model.Add(t[('A', 6)] - t[('C', 5)] - M * x[(5, 'A', 'C')] >= -M)
    model.Add(y[(5, 'A', 'C', 0)] + y[(5, 'A', 'C', 1)] + x[(5, 'A', 'C')] == 1)

    model.Add(t[('D', 5)] - t[('A', 6)] - M * y[(5, 'A', 'D', 0)] >= -M)
    model.Add(t[('A', 5)] - t[('D', 4)] - M * y[(5, 'A', 'D', 1)] >= -M)
    model.Add(t[('D', 4)] - t[('A', 5)] - M * x[(5, 'A', 'D')] >= -M)
    model.Add(t[('A', 6)] - t[('D', 5)] - M * x[(5, 'A', 'D')] >= -M)
    model.Add(y[(5, 'A', 'D', 0)] + y[(5, 'A', 'D', 1)] + x[(5, 'A', 'D')] == 1)

    model.Add(t[('C', 5)] - t[('B', 6)] - M * y[(5, 'B', 'C', 0)] >= -M)
    model.Add(t[('B', 5)] - t[('C', 4)] - M * y[(5, 'B', 'C', 1)] >= -M)
    model.Add(t[('C', 4)] - t[('B', 5)] - M * x[(5, 'B', 'C')] >= -M)
    model.Add(t[('B', 6)] - t[('C', 5)] - M * x[(5, 'B', 'C')] >= -M)
    model.Add(y[(5, 'B', 'C', 0)] + y[(5, 'B', 'C', 1)] + x[(5, 'B', 'C')] == 1)

    model.Add(t[('D', 5)] - t[('B', 6)] - M * y[(5, 'B', 'D', 0)] >= -M)
    model.Add(t[('B', 5)] - t[('D', 4)] - M * y[(5, 'B', 'D', 1)] >= -M)
    model.Add(t[('D', 4)] - t[('B', 5)] - M * x[(5, 'B', 'D')] >= -M)
    model.Add(t[('B', 6)] - t[('D', 5)] - M * x[(5, 'B', 'D')] >= -M)
    model.Add(y[(5, 'B', 'D', 0)] + y[(5, 'B', 'D', 1)] + x[(5, 'B', 'D')] == 1)

    model.Add(t[('D', 5)] - t[('C', 4)] - M * y[(5, 'C', 'D', 0)] >= -M)
    model.Add(t[('C', 5)] - t[('D', 4)] - M * y[(5, 'C', 'D', 1)] >= -M)
    model.Add(t[('D', 4)] - t[('C', 5)] - M * x[(5, 'C', 'D')] >= -M)
    model.Add(t[('C', 4)] - t[('D', 5)] - M * x[(5, 'C', 'D')] >= -M)
    model.Add(y[(5, 'C', 'D', 0)] + y[(5, 'C', 'D', 1)] + x[(5, 'C', 'D')] == 1)

    # Maintenance constraints
    model.Add(t[('A', 5)] + 72 * maintenance_flag['A'] <= 137)
    model.Add(t[('A', 5)] + 72 * maintenance_flag['A'] >= 88)
    model.Add(t[('B', 5)] + 72 * maintenance_flag['B'] <= 137)
    model.Add(t[('B', 5)] + 72 * maintenance_flag['B'] >= 88)
    model.Add(t[('C', 5)] + 72 * maintenance_flag['C'] <= 137)
    model.Add(t[('C', 5)] + 72 * maintenance_flag['C'] >= 88)
    model.Add(t[('D', 5)] + 72 * maintenance_flag['D'] <= 137)
    model.Add(t[('D', 5)] + 72 * maintenance_flag['D'] >= 88)

    # --- Define Objective ---
    objective_expr = tf['A'] + tf['B'] + tf['C'] + tf['D'] - 72
    model.Minimize(objective_expr)

    return model

if __name__ == '__main__':
    # To solve the model, you can do the following:
    model = build_railway_scheduling_group_1()
    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print(f'Minimum of objective function: {solver.ObjectiveValue() + 72}') # Add back constant for original value
        # You can print variable values here, for example:
        # for train in ['A', 'B', 'C', 'D']:
        #     print(f'tf[{train}] = {solver.Value(tf[train])}')
    else:
        print('No solution found.')
