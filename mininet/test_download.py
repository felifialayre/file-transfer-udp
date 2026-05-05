import pytest

from topology import run


@pytest.mark.timeout(120)
def assert_time(file):
    upload_time = run("download.sh", file, "saw", "")

    assert (upload_time / 60) <= 2.0


def test_816kb():
    assert_time("816KB.jpg")


def test_1_9mb():
    assert_time("1.9MB.jpg")


def test_3_3mb():
    assert_time("3.3MB.jpg")


def test_5_3mb():
    assert_time("5.3MB.jpg")
