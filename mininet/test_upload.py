from topology import run

def test_20kb():
    upload_time = run("upload", "20kb.bin")

    assert (upload_time / 60) <= 2.0