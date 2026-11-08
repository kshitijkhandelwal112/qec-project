import numpy as np

def test_hadamard_twice_is_identity():
    H = np.array([[1,1],
                 [1,-1]])*(1/np.sqrt(2))
    # Made hadamard: 2x2 matrix, entries +-1, all times 1/sqrt(2)
    I = np.eye(2) # NumPy has a function for the 2x2 identity
    result = H @ H # multiply H by H using the @ operator
    # Now, assert the result matches I using np.allclose
    assert np.allclose(result,I)