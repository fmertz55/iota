import sys
sys.path.insert(0,'/home/claude/t5/repro')
import cases as C
def f(i):
    return i, C.run_case(C.INPUTS['cases'][i])
def g(col):
    return C.run_elastic(col)
