from pathlib import Path
from typing import final, override

from manga_creator.domain.archive_extractor_repository import (
    ArchiveExtractorRepository,
    ExtractedImage,
)

PROJECT_ROOT = Path(__file__).parent.parent
FAKE_ARCHIVE_PREFIX: str = str(PROJECT_ROOT / 'tmp' / 'fake-')


def create_files(root: Path, *names: str) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_bytes(name.encode())


@final
class FakeArchiveExtractorRepository(ArchiveExtractorRepository):
    @override
    def supports(self, archive_path: str) -> bool:
        return archive_path.startswith(FAKE_ARCHIVE_PREFIX)

    @override
    def extract_images(self, archive_path: str) -> list[ExtractedImage]:
        amount: int = int(Path(archive_path.removeprefix(FAKE_ARCHIVE_PREFIX)).stem)
        return [ExtractedImage(b'', count + 1) for count in range(amount)]
