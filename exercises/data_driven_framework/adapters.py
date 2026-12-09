from exercises.file_handling.csv_test_runner import (
    execute_test,
)

from exercises.oop.mini_framework.models import (
    TestResult,
    TestStatus,
)

from exercises.oop.mini_framework.test_cases import (
    BaseTestCase,
)


class CSVTestCase(BaseTestCase):

    def __init__(self, record: dict):

        super().__init__(record["id"])

        self._record = record.copy()

    def execute(self) -> TestResult:

        result = execute_test(self._record)

        return TestResult(
            test_id=result["id"],
            status=TestStatus(result["status"]),
            message=result["message"],
        )


def build_test_cases(
    records: list[dict],
) -> list[BaseTestCase]:

    return [
        CSVTestCase(record)
        for record in records
    ]