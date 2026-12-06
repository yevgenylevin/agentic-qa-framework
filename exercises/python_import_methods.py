from math import sqrt
from random import choice, uniform
from datetime import datetime
import time as t

print("Square root:", sqrt(144))
print("Random status:", choice([201, 403, 200, 404, 500]))
print("Execution time:", datetime.now())

max_response_time = 1.0
response_time = uniform(0.1, 2.0)
performance_passed = response_time <= max_response_time

print(f"Generated response time: {response_time:.3f}")
print(f"Performance validation: {'PASSED' if performance_passed else 'FAILED'}")

start_time = t.perf_counter()
t.sleep(0.5)
end_time = t.perf_counter()

duration = end_time - start_time

print(f"Execution duration: {duration:.3f} seconds")
