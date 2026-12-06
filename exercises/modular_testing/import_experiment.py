print("Before import")

from . import runner

print("After import")

runner.run_tests()