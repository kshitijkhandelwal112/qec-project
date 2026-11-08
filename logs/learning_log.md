# 2026-11-08, Topic 0 (setup)
## Learned
- What a virtual environment is.
- Creating a virtual environment (venv).
- What a test is.
- Built the Hadamard matrix with np.array; learnt np.eye and np.sqrt functions of numpy, that represent identity matrix, and square root respectively.
- allclose function of numpy, used to check whether 2 matrices are APPROXIMATELY equal
## Verified
- Hadamard gate applied twice gives identity matrix (via pytest)
- Removing factor of 1/sqrt(2) caused the assert to fail, because it gives another matrix on multiplying, that's not identity, rather a multiple of identity (that has factor of 2).
- np.array_equal(H@H,I) is False though np.allclose(H@H,I) is true. Off-diagonal entries are slightly below 0 (about -2.2e-17).
## Unclear
- But the approximation, and minor floating-point related errors are still unclear.
## Next Step
- Learning GF(2) arithmetic