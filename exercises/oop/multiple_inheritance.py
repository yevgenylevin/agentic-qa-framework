class BaseTestCase:
    def execute(self) -> None:
        print("BaseTestCase: Executing test")


class LoggingTestCase(BaseTestCase):
    def execute(self) -> None:
        print("LoggingTestCase: Starting log")

        super().execute()

        print("LoggingTestCase: Closing log")


class ReportingTestCase(BaseTestCase):
    def execute(self) -> None:
        print("ReportingTestCase: Starting report")

        super().execute()

        print("ReportingTestCase: Completing report")


class AdvancedTestCase(
    LoggingTestCase,
    ReportingTestCase
):
    def execute(self) -> None:
        print("AdvancedTestCase: Preparing execution")

        super().execute()

        print("AdvancedTestCase: Execution completed")


test_case = AdvancedTestCase()

print("--- Test execution ---")

test_case.execute()

print("\n--- Method Resolution Order ---")

for cls in AdvancedTestCase.mro():
    print(cls.__name__)

print("\n--- Reversed inheritance order ---")


class ReversedTestCase(
    ReportingTestCase,
    LoggingTestCase
):
    pass


reversed_test = ReversedTestCase()

reversed_test.execute()

print("\n--- Reversed Method Resolution Order ---")

for cls in ReversedTestCase.mro():
    print(cls.__name__)

print("\n--- Non-cooperative inheritance ---")


class BrokenLoggingTestCase(BaseTestCase):
    def execute(self) -> None:
        print("BrokenLoggingTestCase: Starting log")

        BaseTestCase.execute(self)

        print("BrokenLoggingTestCase: Closing log")


class BrokenAdvancedTestCase(
    BrokenLoggingTestCase,
    ReportingTestCase
):
    pass


broken_test = BrokenAdvancedTestCase()

broken_test.execute()

print("\n--- Broken Method Resolution Order ---")

for cls in BrokenAdvancedTestCase.mro():
    print(cls.__name__)