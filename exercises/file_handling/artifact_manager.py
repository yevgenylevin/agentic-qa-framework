import re

from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory


class ArtifactManager:

    CATEGORIES = (
        "reports",
        "logs",
        "screenshots",
        "traces"
    )

    def __init__(self, base_path: Path, run_id: str):

        self._validate_component(run_id, "Run ID")

        self._base_path = base_path.resolve()
        self._run_id = run_id

        self._run_path = self._safe_child(
            self._base_path,
            run_id
        )

        self._initialized = False

    @staticmethod
    def _validate_component(
        value: str,
        label: str
    ) -> None:

        if not isinstance(value, str):
            raise TypeError(
                f"{label} must be a string"
            )

        if not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_.-]*",
            value
        ):
            raise ValueError(
                f"Invalid {label}: {value!r}"
            )

        if value.endswith("."):
            raise ValueError(
                f"{label} must not end with a dot"
            )

        if PureWindowsPath(value).is_reserved():
            raise ValueError(
                f"Reserved filesystem name: {value}"
            )

    @staticmethod
    def _safe_child(
        parent: Path,
        name: str
    ) -> Path:

        candidate = parent / name
        resolved = candidate.resolve()

        if (
            resolved.parent != parent
            or resolved != candidate
        ):
            raise ValueError(
                f"Unsafe artifact path: {candidate}"
            )

        return resolved

    def _require_initialized(self) -> None:

        if not self._initialized:
            raise RuntimeError(
                "Artifact manager is not initialized"
            )

    @property
    def run_path(self) -> Path:
        return self._run_path

    def initialize(self) -> None:

        if self._initialized:
            raise RuntimeError(
                "Artifact manager is already initialized"
            )

        self._base_path.mkdir(
            parents=True,
            exist_ok=True
        )

        self._run_path.mkdir(
            exist_ok=False
        )

        for category in self.CATEGORIES:
            category_path = self._safe_child(
                self._run_path,
                category
            )

            category_path.mkdir()

        self._initialized = True

    def get_category_path(
        self,
        category: str
    ) -> Path:

        self._require_initialized()

        if category not in self.CATEGORIES:
            raise ValueError(
                f"Unsupported artifact category: {category}"
            )

        run_path = self._safe_child(
            self._base_path,
            self._run_id
        )

        category_path = self._safe_child(
            run_path,
            category
        )

        if not category_path.is_dir():
            raise NotADirectoryError(category_path)

        return category_path

    def get_artifact_path(
        self,
        category: str,
        filename: str
    ) -> Path:

        self._validate_component(
            filename,
            "Filename"
        )

        category_path = self.get_category_path(category)

        artifact_path = self._safe_child(
            category_path,
            filename
        )

        if artifact_path.is_dir():
            raise IsADirectoryError(artifact_path)

        return artifact_path

    def list_artifacts(self) -> list[Path]:

        self._require_initialized()

        artifacts = []

        for category in self.CATEGORIES:

            category_path = self.get_category_path(
                category
            )

            for path in category_path.iterdir():

                if path.is_file():

                    artifacts.append(
                        self.get_artifact_path(
                            category,
                            path.name
                        )
                    )

        return sorted(artifacts)


def main() -> None:
    with TemporaryDirectory(
        prefix="qa_artifact_manager_"
    ) as temp_directory:

        workspace = Path(temp_directory)

        manager = ArtifactManager(
            workspace,
            "RUN-001"
        )

        manager.initialize()

        report = manager.get_artifact_path(
            "reports",
            "results.txt"
        )

        report.write_text(
            "TC-001: PASSED\n",
            encoding="utf-8"
        )

        log = manager.get_artifact_path(
            "logs",
            "execution.log"
        )

        log.write_text(
            "Execution completed",
            encoding="utf-8"
        )

        print(f"Run directory: {manager.run_path}")

        print("\n--- Categories ---")

        for category in manager.CATEGORIES:
            path = manager.get_category_path(category)

            print(f"{category}: {path.is_dir()}")

        print("\n--- Generated artifacts ---")

        for artifact in manager.list_artifacts():
            print(artifact.relative_to(manager.run_path))

        print(
            f"\nTotal artifacts: "
            f"{len(manager.list_artifacts())}"
        )


if __name__ == "__main__":
    main()