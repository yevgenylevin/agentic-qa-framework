api_response = {
    "statua_code": None
}

try:
    status_code = int(api_response["status_code"])

except KeyError as error:
    print(f"Missing mandatory field: {error}")

except ValueError as error:
    print(f"Invalid value: {error}")

except TypeError as error:
    print(f"Invalid data type: {error}")

else:
    print(f"Status code: {status_code}")
    print("Response successfully processed")

finally:
    print("Cleaning up resources")

print("Execution completed")