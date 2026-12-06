attempt = 1
max_attempts = 5
service_available = False

while not service_available and attempt <= max_attempts:
    if attempt == 3:
        service_available = True
        print(f"Attempt {attempt}: Service available")
    else:
        print(f"Attempt {attempt}: Service unavailable")
    attempt += 1

print(f"\nService availability: {service_available}")