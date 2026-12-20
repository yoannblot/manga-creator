from typing import final

from hypothesis import given, settings
from hypothesis import strategies as st

from manga_creator.domain.page_image import PageImage

POSITIONS = st.tuples(st.integers(0, 9999), st.integers(0, 999))


@final
class TestPageImage:
    def test_it_has_a_file_name(self) -> None:
        assert PageImage(12, 3, 'png', b'').file_name() == '0012-003.png'


# Outside the class: mutmut reruns tests with new instances, which Hypothesis refuses
@settings(deadline=None)
@given(st.lists(POSITIONS, unique=True))
def test_alphabetical_order_is_the_reading_order(positions: list[tuple[int, int]]) -> None:
    names = [PageImage(chapter, page, 'jpg', b'').file_name() for chapter, page in sorted(positions)]
    assert names == sorted(names)
