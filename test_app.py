from app import review
assert review('def f(x=[]):\n    return x') == [(1, 'Mutable default argument')]
assert review('def f(x=None):\n    return x') == []
print('Review tests passed')
