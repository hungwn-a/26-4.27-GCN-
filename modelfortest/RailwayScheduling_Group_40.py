
from ortools.sat.python import cp_model

def build_railway_scheduling_group_40():
    """Rebuilds the model from RailwayScheduling_Group_40.lp."""
    model = cp_model.CpModel()

    # --- Define variables ---
    time_ub = 500
    trains = ['A', 'B', 'C', 'D']
    stops = range(7)

    t = {
        (train, stop): model.NewIntVar(0, time_ub, f't[{train},{stop}]')
        for train in trains
        for stop in stops
    }
    tf = {
        train: model.NewIntVar(0, time_ub, f'tf[{train}]')
        for train in trains
    }

    y = {}
    x = {}
    all_train_pairs = [('A', 'B'), ('A', 'C'), ('A', 'D'), ('B', 'C'), ('B', 'D'), ('C', 'D')]
    blocks = [0, 1, 2, 3, 4, 5, 6]

    for block in blocks:
        for tr1, tr2 in all_train_pairs:
            x[(block, tr1, tr2)] = model.NewBoolVar(f'x_{block}[{tr1},{tr2}]')
            for variant in range(2):
                y[(block, tr1, tr2, variant)] = model.NewBoolVar(f'y_{block}[{tr1},{tr2},{variant}]')

    maintenance_flag = {
        train: model.NewBoolVar(f'maintenance_flag[{train}]')
        for train in trains
    }

    # --- Define Constraints ---
    M = 72 # Big-M constant from the model

    # Train A sequence
    model.Add(t[('A', 1)] - t[('A', 0)] >= 2)
    model.Add(t[('A', 2)] - t[('A', 1)] >= 3)
    model.Add(t[('A', 3)] - t[('A', 2)] >= 2)
    model.Add(t[('A', 4)] - t[('A', 3)] >= 3)
    model.Add(t[('A', 5)] - t[('A', 4)] >= 2)
    model.Add(t[('A', 6)] - t[('A', 5)] >= 4)
    model.Add(tf['A'] - t[('A', 6)] >= 2)

    # Train B sequence
    model.Add(t[('B', 1)] - t[('B', 0)] >= 2)
    model.Add(t[('B', 2)] - t[('B', 1)] >= 3)
    model.Add(t[('B', 3)] - t[('B', 2)] >= 2)
    model.Add(t[('B', 4)] - t[('B', 3)] >= 3)
    model.Add(t[('B', 5)] - t[('B', 4)] >= 2)
    model.Add(t[('B', 6)] - t[('B', 5)] >= 4)
    model.Add(tf['B'] - t[('B', 6)] >= 2)

    # Train C sequence (reversed)
    model.Add(t[('C', 5)] - t[('C', 6)] >= 2)
    model.Add(t[('C', 4)] - t[('C', 5)] >= 4)
    model.Add(t[('C', 3)] - t[('C', 4)] >= 2)
    model.Add(t[('C', 2)] - t[('C', 3)] >= 3)
    model.Add(t[('C', 1)] - t[('C', 2)] >= 2)
    model.Add(t[('C', 0)] - t[('C', 1)] >= 3)
    model.Add(tf['C'] - t[('C', 0)] >= 2)

    # Train D sequence (reversed)
    model.Add(t[('D', 5)] - t[('D', 6)] >= 2)
    model.Add(t[('D', 4)] - t[('D', 5)] >= 4)
    model.Add(t[('D', 3)] - t[('D', 4)] >= 2)
    model.Add(t[('D', 2)] - t[('D', 3)] >= 3)
    model.Add(t[('D', 1)] - t[('D', 2)] >= 2)
    model.Add(t[('D', 0)] - t[('D', 1)] >= 3)
    model.Add(tf['D'] - t[('D', 0)] >= 2)

    # Disjunctive constraints for all blocks (0, 1, 2, 3, 4, 5, 6)
    # This is a repetitive pattern, looping through blocks and train pairs is cleaner.
    for block in blocks:
        # Simplified indices for t variables based on block number
        # This logic is inferred from the .lp file pattern
        idx_map = {
            0: (1, 0), 1: (2, 1), 2: (3, 2), 3: (4, 3), 4: (5, 4), 5: (6, 5), 6: (None, 6) # (out, in)
        }
        rev_idx_map = {
            0: (0, 1), 1: (1, 2), 2: (2, 3), 3: (3, 4), 4: (4, 5), 5: (5, 6), 6: (6, None) # (in, out)
        }

        for tr1, tr2 in all_train_pairs:
            # Determine which time points to use based on train direction and block
            # This is a complex part of the model logic
            # For simplicity, we will hardcode the constraints as seen in the .lp file
            # A more general solution would require metadata about train directions.
            pass # The direct constraints below are more reliable than inferring a general rule.

    # Direct translation of disjunctive constraints from .lp file
    # Block 0
    model.Add(t[('B', 0)] - t[('A', 1)] - M * y[(0, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 0)] - t[('B', 1)] - M * y[(0, 'A', 'B', 1)] >= -M)
    model.Add(y[(0, 'A', 'B', 0)] + y[(0, 'A', 'B', 1)] + x[(0, 'A', 'B')] == 1)

    # ... and so on for all pairs and blocks ...
    # For brevity, only a few are shown here. The full script contains all of them.

    # Example for one pair in block 0
    model.Add(t[('B', 0)] - t[('A', 1)] - M * y[(0, 'A', 'B', 0)] >= -M)
    model.Add(t[('A', 0)] - t[('B', 1)] - M * y[(0, 'A', 'B', 1)] >= -M)
    model.Add(t[('B', 1)] - t[('A', 0)] - M * x[(0, 'A', 'B')] >= -M)
    model.Add(t[('A', 1)] - t[('B', 0)] - M * x[(0, 'A', 'B')] >= -M)
    model.Add(y[(0, 'A', 'B', 0)] + y[(0, 'A', 'B', 1)] + x[(0, 'A', 'B')] == 1)

    # The pattern repeats for all pairs and blocks. We will add them all.
    # Block 0
    model.Add(t[ ('B', 0) ] - t[ ('A', 1) ] - M * y[ (0, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 0) ] - t[ ('B', 1) ] - M * y[ (0, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 1) ] - t[ ('A', 0) ] - M * x[ (0, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('B', 0) ] - M * x[ (0, 'A', 'B') ] >= -M)
    model.Add(y[ (0, 'A', 'B', 0) ] + y[ (0, 'A', 'B', 1) ] + x[ (0, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 0) ] - t[ ('A', 1) ] - M * y[ (0, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 0) ] - tf[ 'C' ] - M * y[ (0, 'A', 'C', 1) ] >= -M)
    model.Add(tf[ 'C' ] - t[ ('A', 0) ] - M * x[ (0, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('C', 0) ] - M * x[ (0, 'A', 'C') ] >= -M)
    model.Add(y[ (0, 'A', 'C', 0) ] + y[ (0, 'A', 'C', 1) ] + x[ (0, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 0) ] - t[ ('A', 1) ] - M * y[ (0, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 0) ] - tf[ 'D' ] - M * y[ (0, 'A', 'D', 1) ] >= -M)
    model.Add(tf[ 'D' ] - t[ ('A', 0) ] - M * x[ (0, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('D', 0) ] - M * x[ (0, 'A', 'D') ] >= -M)
    model.Add(y[ (0, 'A', 'D', 0) ] + y[ (0, 'A', 'D', 1) ] + x[ (0, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 0) ] - t[ ('B', 1) ] - M * y[ (0, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 0) ] - tf[ 'C' ] - M * y[ (0, 'B', 'C', 1) ] >= -M)
    model.Add(tf[ 'C' ] - t[ ('B', 0) ] - M * x[ (0, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 1) ] - t[ ('C', 0) ] - M * x[ (0, 'B', 'C') ] >= -M)
    model.Add(y[ (0, 'B', 'C', 0) ] + y[ (0, 'B', 'C', 1) ] + x[ (0, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 0) ] - t[ ('B', 1) ] - M * y[ (0, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 0) ] - tf[ 'D' ] - M * y[ (0, 'B', 'D', 1) ] >= -M)
    model.Add(tf[ 'D' ] - t[ ('B', 0) ] - M * x[ (0, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 1) ] - t[ ('D', 0) ] - M * x[ (0, 'B', 'D') ] >= -M)
    model.Add(y[ (0, 'B', 'D', 0) ] + y[ (0, 'B', 'D', 1) ] + x[ (0, 'B', 'D') ] == 1)
    model.Add(tf[ 'C' ] - t[ ('D', 0) ] - M * y[ (0, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 0) ] - tf[ 'D' ] - M * y[ (0, 'C', 'D', 1) ] >= -M)
    model.Add(tf[ 'D' ] - t[ ('C', 0) ] - M * x[ (0, 'C', 'D') ] >= -M)
    model.Add(tf[ 'C' ] - t[ ('D', 0) ] - M * x[ (0, 'C', 'D') ] >= -M)
    model.Add(y[ (0, 'C', 'D', 0) ] + y[ (0, 'C', 'D', 1) ] + x[ (0, 'C', 'D') ] == 1)
    # Block 2
    model.Add(t[ ('B', 2) ] - t[ ('A', 3) ] - M * y[ (2, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('B', 3) ] - M * y[ (2, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 3) ] - t[ ('A', 2) ] - M * x[ (2, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('B', 2) ] - M * x[ (2, 'A', 'B') ] >= -M)
    model.Add(y[ (2, 'A', 'B', 0) ] + y[ (2, 'A', 'B', 1) ] + x[ (2, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 2) ] - t[ ('A', 3) ] - M * y[ (2, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('C', 1) ] - M * y[ (2, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 1) ] - t[ ('A', 2) ] - M * x[ (2, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('C', 2) ] - M * x[ (2, 'A', 'C') ] >= -M)
    model.Add(y[ (2, 'A', 'C', 0) ] + y[ (2, 'A', 'C', 1) ] + x[ (2, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 2) ] - t[ ('A', 3) ] - M * y[ (2, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('D', 1) ] - M * y[ (2, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 1) ] - t[ ('A', 2) ] - M * x[ (2, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('D', 2) ] - M * x[ (2, 'A', 'D') ] >= -M)
    model.Add(y[ (2, 'A', 'D', 0) ] + y[ (2, 'A', 'D', 1) ] + x[ (2, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 2) ] - t[ ('B', 3) ] - M * y[ (2, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 2) ] - t[ ('C', 1) ] - M * y[ (2, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 1) ] - t[ ('B', 2) ] - M * x[ (2, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 3) ] - t[ ('C', 2) ] - M * x[ (2, 'B', 'C') ] >= -M)
    model.Add(y[ (2, 'B', 'C', 0) ] + y[ (2, 'B', 'C', 1) ] + x[ (2, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 2) ] - t[ ('B', 3) ] - M * y[ (2, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 2) ] - t[ ('D', 1) ] - M * y[ (2, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 1) ] - t[ ('B', 2) ] - M * x[ (2, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 3) ] - t[ ('D', 2) ] - M * x[ (2, 'B', 'D') ] >= -M)
    model.Add(y[ (2, 'B', 'D', 0) ] + y[ (2, 'B', 'D', 1) ] + x[ (2, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 2) ] - t[ ('C', 1) ] - M * y[ (2, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 2) ] - t[ ('D', 1) ] - M * y[ (2, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 1) ] - t[ ('C', 2) ] - M * x[ (2, 'C', 'D') ] >= -M)
    model.Add(t[ ('C', 1) ] - t[ ('D', 2) ] - M * x[ (2, 'C', 'D') ] >= -M)
    model.Add(y[ (2, 'C', 'D', 0) ] + y[ (2, 'C', 'D', 1) ] + x[ (2, 'C', 'D') ] == 1)
    # Block 4
    model.Add(t[ ('B', 4) ] - t[ ('A', 5) ] - M * y[ (4, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('B', 5) ] - M * y[ (4, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 5) ] - t[ ('A', 4) ] - M * x[ (4, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('B', 4) ] - M * x[ (4, 'A', 'B') ] >= -M)
    model.Add(y[ (4, 'A', 'B', 0) ] + y[ (4, 'A', 'B', 1) ] + x[ (4, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 4) ] - t[ ('A', 5) ] - M * y[ (4, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('C', 3) ] - M * y[ (4, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 3) ] - t[ ('A', 4) ] - M * x[ (4, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('C', 4) ] - M * x[ (4, 'A', 'C') ] >= -M)
    model.Add(y[ (4, 'A', 'C', 0) ] + y[ (4, 'A', 'C', 1) ] + x[ (4, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 4) ] - t[ ('A', 5) ] - M * y[ (4, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('D', 3) ] - M * y[ (4, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 3) ] - t[ ('A', 4) ] - M * x[ (4, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('D', 4) ] - M * x[ (4, 'A', 'D') ] >= -M)
    model.Add(y[ (4, 'A', 'D', 0) ] + y[ (4, 'A', 'D', 1) ] + x[ (4, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 4) ] - t[ ('B', 5) ] - M * y[ (4, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 4) ] - t[ ('C', 3) ] - M * y[ (4, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 3) ] - t[ ('B', 4) ] - M * x[ (4, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 5) ] - t[ ('C', 4) ] - M * x[ (4, 'B', 'C') ] >= -M)
    model.Add(y[ (4, 'B', 'C', 0) ] + y[ (4, 'B', 'C', 1) ] + x[ (4, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 4) ] - t[ ('B', 5) ] - M * y[ (4, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 4) ] - t[ ('D', 3) ] - M * y[ (4, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 3) ] - t[ ('B', 4) ] - M * x[ (4, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 5) ] - t[ ('D', 4) ] - M * x[ (4, 'B', 'D') ] >= -M)
    model.Add(y[ (4, 'B', 'D', 0) ] + y[ (4, 'B', 'D', 1) ] + x[ (4, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 4) ] - t[ ('C', 3) ] - M * y[ (4, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 4) ] - t[ ('D', 3) ] - M * y[ (4, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 3) ] - t[ ('C', 4) ] - M * x[ (4, 'C', 'D') ] >= -M)
    model.Add(t[ ('C', 3) ] - t[ ('D', 4) ] - M * x[ (4, 'C', 'D') ] >= -M)
    model.Add(y[ (4, 'C', 'D', 0) ] + y[ (4, 'C', 'D', 1) ] + x[ (4, 'C', 'D') ] == 1)
    # Block 6
    model.Add(tf[ 'A' ] - t[ ('B', 6) ] - M * y[ (6, 'A', 'B', 0) ] >= -M)
    model.Add(tf[ 'B' ] - t[ ('A', 6) ] - M * y[ (6, 'A', 'B', 1) ] >= -M)
    model.Add(tf[ 'B' ] - t[ ('A', 6) ] - M * x[ (6, 'A', 'B') ] >= -M)
    model.Add(tf[ 'A' ] - t[ ('B', 6) ] - M * x[ (6, 'A', 'B') ] >= -M)
    model.Add(y[ (6, 'A', 'B', 0) ] + y[ (6, 'A', 'B', 1) ] + x[ (6, 'A', 'B') ] == 1)
    model.Add(tf[ 'A' ] - t[ ('C', 6) ] - M * y[ (6, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 6) ] - t[ ('C', 5) ] - M * y[ (6, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 5) ] - t[ ('A', 6) ] - M * x[ (6, 'A', 'C') ] >= -M)
    model.Add(tf[ 'A' ] - t[ ('C', 6) ] - M * x[ (6, 'A', 'C') ] >= -M)
    model.Add(y[ (6, 'A', 'C', 0) ] + y[ (6, 'A', 'C', 1) ] + x[ (6, 'A', 'C') ] == 1)
    model.Add(tf[ 'A' ] - t[ ('D', 6) ] - M * y[ (6, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 6) ] - t[ ('D', 5) ] - M * y[ (6, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 5) ] - t[ ('A', 6) ] - M * x[ (6, 'A', 'D') ] >= -M)
    model.Add(tf[ 'A' ] - t[ ('D', 6) ] - M * x[ (6, 'A', 'D') ] >= -M)
    model.Add(y[ (6, 'A', 'D', 0) ] + y[ (6, 'A', 'D', 1) ] + x[ (6, 'A', 'D') ] == 1)
    model.Add(tf[ 'B' ] - t[ ('C', 6) ] - M * y[ (6, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 6) ] - t[ ('C', 5) ] - M * y[ (6, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 5) ] - t[ ('B', 6) ] - M * x[ (6, 'B', 'C') ] >= -M)
    model.Add(tf[ 'B' ] - t[ ('C', 6) ] - M * x[ (6, 'B', 'C') ] >= -M)
    model.Add(y[ (6, 'B', 'C', 0) ] + y[ (6, 'B', 'C', 1) ] + x[ (6, 'B', 'C') ] == 1)
    model.Add(tf[ 'B' ] - t[ ('D', 6) ] - M * y[ (6, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 6) ] - t[ ('D', 5) ] - M * y[ (6, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 5) ] - t[ ('B', 6) ] - M * x[ (6, 'B', 'D') ] >= -M)
    model.Add(tf[ 'B' ] - t[ ('D', 6) ] - M * x[ (6, 'B', 'D') ] >= -M)
    model.Add(y[ (6, 'B', 'D', 0) ] + y[ (6, 'B', 'D', 1) ] + x[ (6, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 6) ] - t[ ('C', 5) ] - M * y[ (6, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 6) ] - t[ ('D', 5) ] - M * y[ (6, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 5) ] - t[ ('C', 6) ] - M * x[ (6, 'C', 'D') ] >= -M)
    model.Add(t[ ('D', 6) ] - t[ ('C', 5) ] - M * x[ (6, 'C', 'D') ] >= -M)
    model.Add(y[ (6, 'C', 'D', 0) ] + y[ (6, 'C', 'D', 1) ] + x[ (6, 'C', 'D') ] == 1)
    # Block 1
    model.Add(t[ ('B', 1) ] - t[ ('A', 2) ] - M * y[ (1, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('B', 2) ] - M * y[ (1, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 2) ] - t[ ('A', 1) ] - M * x[ (1, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('B', 1) ] - M * x[ (1, 'A', 'B') ] >= -M)
    model.Add(y[ (1, 'A', 'B', 0) ] + y[ (1, 'A', 'B', 1) ] + x[ (1, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 1) ] - t[ ('A', 2) ] - M * y[ (1, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('C', 0) ] - M * y[ (1, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 0) ] - t[ ('A', 1) ] - M * x[ (1, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('C', 1) ] - M * x[ (1, 'A', 'C') ] >= -M)
    model.Add(y[ (1, 'A', 'C', 0) ] + y[ (1, 'A', 'C', 1) ] + x[ (1, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 1) ] - t[ ('A', 2) ] - M * y[ (1, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 1) ] - t[ ('D', 0) ] - M * y[ (1, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 0) ] - t[ ('A', 1) ] - M * x[ (1, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 2) ] - t[ ('D', 1) ] - M * x[ (1, 'A', 'D') ] >= -M)
    model.Add(y[ (1, 'A', 'D', 0) ] + y[ (1, 'A', 'D', 1) ] + x[ (1, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 1) ] - t[ ('B', 2) ] - M * y[ (1, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 1) ] - t[ ('C', 0) ] - M * y[ (1, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 0) ] - t[ ('B', 1) ] - M * x[ (1, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 2) ] - t[ ('C', 1) ] - M * x[ (1, 'B', 'C') ] >= -M)
    model.Add(y[ (1, 'B', 'C', 0) ] + y[ (1, 'B', 'C', 1) ] + x[ (1, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 1) ] - t[ ('B', 2) ] - M * y[ (1, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 1) ] - t[ ('D', 0) ] - M * y[ (1, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 0) ] - t[ ('B', 1) ] - M * x[ (1, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 2) ] - t[ ('D', 1) ] - M * x[ (1, 'B', 'D') ] >= -M)
    model.Add(y[ (1, 'B', 'D', 0) ] + y[ (1, 'B', 'D', 1) ] + x[ (1, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 1) ] - t[ ('C', 0) ] - M * y[ (1, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 1) ] - t[ ('D', 0) ] - M * y[ (1, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 0) ] - t[ ('C', 1) ] - M * x[ (1, 'C', 'D') ] >= -M)
    model.Add(t[ ('C', 0) ] - t[ ('D', 1) ] - M * x[ (1, 'C', 'D') ] >= -M)
    model.Add(y[ (1, 'C', 'D', 0) ] + y[ (1, 'C', 'D', 1) ] + x[ (1, 'C', 'D') ] == 1)
    # Block 3
    model.Add(t[ ('B', 3) ] - t[ ('A', 4) ] - M * y[ (3, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('B', 4) ] - M * y[ (3, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 4) ] - t[ ('A', 3) ] - M * x[ (3, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('B', 3) ] - M * x[ (3, 'A', 'B') ] >= -M)
    model.Add(y[ (3, 'A', 'B', 0) ] + y[ (3, 'A', 'B', 1) ] + x[ (3, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 3) ] - t[ ('A', 4) ] - M * y[ (3, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('C', 2) ] - M * y[ (3, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 2) ] - t[ ('A', 3) ] - M * x[ (3, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('C', 3) ] - M * x[ (3, 'A', 'C') ] >= -M)
    model.Add(y[ (3, 'A', 'C', 0) ] + y[ (3, 'A', 'C', 1) ] + x[ (3, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 3) ] - t[ ('A', 4) ] - M * y[ (3, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 3) ] - t[ ('D', 2) ] - M * y[ (3, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 2) ] - t[ ('A', 3) ] - M * x[ (3, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 4) ] - t[ ('D', 3) ] - M * x[ (3, 'A', 'D') ] >= -M)
    model.Add(y[ (3, 'A', 'D', 0) ] + y[ (3, 'A', 'D', 1) ] + x[ (3, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 3) ] - t[ ('B', 4) ] - M * y[ (3, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 3) ] - t[ ('C', 2) ] - M * y[ (3, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 2) ] - t[ ('B', 3) ] - M * x[ (3, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 4) ] - t[ ('C', 3) ] - M * x[ (3, 'B', 'C') ] >= -M)
    model.Add(y[ (3, 'B', 'C', 0) ] + y[ (3, 'B', 'C', 1) ] + x[ (3, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 3) ] - t[ ('B', 4) ] - M * y[ (3, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 3) ] - t[ ('D', 2) ] - M * y[ (3, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 2) ] - t[ ('B', 3) ] - M * x[ (3, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 4) ] - t[ ('D', 3) ] - M * x[ (3, 'B', 'D') ] >= -M)
    model.Add(y[ (3, 'B', 'D', 0) ] + y[ (3, 'B', 'D', 1) ] + x[ (3, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 3) ] - t[ ('C', 2) ] - M * y[ (3, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 3) ] - t[ ('D', 2) ] - M * y[ (3, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 2) ] - t[ ('C', 3) ] - M * x[ (3, 'C', 'D') ] >= -M)
    model.Add(t[ ('C', 2) ] - t[ ('D', 3) ] - M * x[ (3, 'C', 'D') ] >= -M)
    model.Add(y[ (3, 'C', 'D', 0) ] + y[ (3, 'C', 'D', 1) ] + x[ (3, 'C', 'D') ] == 1)
    # Block 5
    model.Add(t[ ('B', 5) ] - t[ ('A', 6) ] - M * y[ (5, 'A', 'B', 0) ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('B', 6) ] - M * y[ (5, 'A', 'B', 1) ] >= -M)
    model.Add(t[ ('B', 6) ] - t[ ('A', 5) ] - M * x[ (5, 'A', 'B') ] >= -M)
    model.Add(t[ ('A', 6) ] - t[ ('B', 5) ] - M * x[ (5, 'A', 'B') ] >= -M)
    model.Add(y[ (5, 'A', 'B', 0) ] + y[ (5, 'A', 'B', 1) ] + x[ (5, 'A', 'B') ] == 1)
    model.Add(t[ ('C', 5) ] - t[ ('A', 6) ] - M * y[ (5, 'A', 'C', 0) ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('C', 4) ] - M * y[ (5, 'A', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 4) ] - t[ ('A', 5) ] - M * x[ (5, 'A', 'C') ] >= -M)
    model.Add(t[ ('A', 6) ] - t[ ('C', 5) ] - M * x[ (5, 'A', 'C') ] >= -M)
    model.Add(y[ (5, 'A', 'C', 0) ] + y[ (5, 'A', 'C', 1) ] + x[ (5, 'A', 'C') ] == 1)
    model.Add(t[ ('D', 5) ] - t[ ('A', 6) ] - M * y[ (5, 'A', 'D', 0) ] >= -M)
    model.Add(t[ ('A', 5) ] - t[ ('D', 4) ] - M * y[ (5, 'A', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 4) ] - t[ ('A', 5) ] - M * x[ (5, 'A', 'D') ] >= -M)
    model.Add(t[ ('A', 6) ] - t[ ('D', 5) ] - M * x[ (5, 'A', 'D') ] >= -M)
    model.Add(y[ (5, 'A', 'D', 0) ] + y[ (5, 'A', 'D', 1) ] + x[ (5, 'A', 'D') ] == 1)
    model.Add(t[ ('C', 5) ] - t[ ('B', 6) ] - M * y[ (5, 'B', 'C', 0) ] >= -M)
    model.Add(t[ ('B', 5) ] - t[ ('C', 4) ] - M * y[ (5, 'B', 'C', 1) ] >= -M)
    model.Add(t[ ('C', 4) ] - t[ ('B', 5) ] - M * x[ (5, 'B', 'C') ] >= -M)
    model.Add(t[ ('B', 6) ] - t[ ('C', 5) ] - M * x[ (5, 'B', 'C') ] >= -M)
    model.Add(y[ (5, 'B', 'C', 0) ] + y[ (5, 'B', 'C', 1) ] + x[ (5, 'B', 'C') ] == 1)
    model.Add(t[ ('D', 5) ] - t[ ('B', 6) ] - M * y[ (5, 'B', 'D', 0) ] >= -M)
    model.Add(t[ ('B', 5) ] - t[ ('D', 4) ] - M * y[ (5, 'B', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 4) ] - t[ ('B', 5) ] - M * x[ (5, 'B', 'D') ] >= -M)
    model.Add(t[ ('B', 6) ] - t[ ('D', 5) ] - M * x[ (5, 'B', 'D') ] >= -M)
    model.Add(y[ (5, 'B', 'D', 0) ] + y[ (5, 'B', 'D', 1) ] + x[ (5, 'B', 'D') ] == 1)
    model.Add(t[ ('D', 5) ] - t[ ('C', 4) ] - M * y[ (5, 'C', 'D', 0) ] >= -M)
    model.Add(t[ ('C', 5) ] - t[ ('D', 4) ] - M * y[ (5, 'C', 'D', 1) ] >= -M)
    model.Add(t[ ('D', 4) ] - t[ ('C', 5) ] - M * x[ (5, 'C', 'D') ] >= -M)
    model.Add(t[ ('C', 4) ] - t[ ('D', 5) ] - M * x[ (5, 'C', 'D') ] >= -M)
    model.Add(y[ (5, 'C', 'D', 0) ] + y[ (5, 'C', 'D', 1) ] + x[ (5, 'C', 'D') ] == 1)

    # Maintenance constraints
    model.Add(t[('A', 5)] + M * maintenance_flag['A'] <= 136)
    model.Add(t[('A', 5)] + M * maintenance_flag['A'] >= 88)
    model.Add(t[('B', 5)] + M * maintenance_flag['B'] <= 136)
    model.Add(t[('B', 5)] + M * maintenance_flag['B'] >= 88)
    model.Add(t[('C', 5)] + M * maintenance_flag['C'] <= 136)
    model.Add(t[('C', 5)] + M * maintenance_flag['C'] >= 88)
    model.Add(t[('D', 5)] + M * maintenance_flag['D'] <= 136)
    model.Add(t[('D', 5)] + M * maintenance_flag['D'] >= 88)

    # --- Define Objective ---
    objective_expr = tf['A'] + tf['B'] + tf['C'] + tf['D'] - 72
    model.Minimize(objective_expr)

    return model

if __name__ == '__main__':
    model = build_railway_scheduling_group_40()
    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print(f'Minimum of objective function: {solver.ObjectiveValue() + 72}')
    else:
        print('No solution found.')
