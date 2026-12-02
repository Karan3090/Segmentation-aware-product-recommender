from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent / "streamlit" / "app.py")


@pytest.mark.parametrize("page", ["Recommend", "Segments", "Evaluation"])
def test_page_renders(page):
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception
    assert at.title[0].value


def test_recommend_page_list_length():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.slider[0].set_value(20).run()
    assert len(at.dataframe[0].value) == 20
