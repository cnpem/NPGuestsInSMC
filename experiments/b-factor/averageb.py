from pymol import cmd, stored


def average_b(selection):
    stored.tempfactor = 0
    stored.atomnumber = 0
    cmd.iterate(selection, "stored.tempfactor = stored.tempfactor + b")
    cmd.iterate(selection, "stored.atomnumber = stored.atomnumber + 1")
    averagetempfactor = stored.tempfactor / stored.atomnumber
    print(f"Your selection: {selection}")
    print(f"sum of B factors: {stored.tempfactor}")
    print(f"number of atoms: {stored.atomnumber}")
    print(f"average B of '{selection}': {averagetempfactor}")


cmd.extend("average_b", average_b)
