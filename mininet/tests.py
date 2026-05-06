from topology import run


def assert_time_and_transfer(file, protocol, script, storage):
    time = run(script, storage, file, protocol, "-v")

    assert (time / 60) <= 2.0

    with open(f"data/{file}", "rb") as data_file:
        original_data = data_file.read()

    if script == "download.sh":
        path = "downloads/"
    else:
        path = "storage/"

    with open(f"{path}{file}", "rb") as data_file:
        new_data = data_file.read()

    assert original_data == new_data


def test1_816kb_saw_download():
    assert_time_and_transfer("816KB.jpg", "saw", "download.sh", "data/")


def test2_1_9mb_saw_download():
    assert_time_and_transfer("1.9MB.jpg", "saw", "download.sh", "data/")


def test3_3_3mb_saw_download():
    assert_time_and_transfer("3.3MB.jpg", "saw", "download.sh", "data/")


def test4_5_3mb_saw_download():
    assert_time_and_transfer("5.3MB.jpg", "saw", "download.sh", "data/")


def test5_816kb_saw_upload():
    assert_time_and_transfer("816KB.jpg", "saw", "upload.sh", "storage/")


def test6_1_9mb_saw_upload():
    assert_time_and_transfer("1.9MB.jpg", "saw", "upload.sh", "storage/")


def test7_3_3mb_saw_upload():
    assert_time_and_transfer("3.3MB.jpg", "saw", "upload.sh", "storage/")


def test8_5_3mb_saw_upload():
    assert_time_and_transfer("5.3MB.jpg", "saw", "upload.sh", "storage/")


def test9_816kb_gbn_download():
    assert_time_and_transfer("816KB.jpg", "gbn", "download.sh", "data/")


def test10_1_9mb_gbn_download():
    assert_time_and_transfer("1.9MB.jpg", "gbn", "download.sh", "data/")


def test11_3_3mb_gbn_download():
    assert_time_and_transfer("3.3MB.jpg", "gbn", "download.sh", "data/")


def test12_5_3mb_gbn_download():
    assert_time_and_transfer("5.3MB.jpg", "gbn", "download.sh", "data/")


def test13_816kb_gbn_upload():
    assert_time_and_transfer("816KB.jpg", "gbn", "upload.sh", "storage/")


def test14_1_9mb_gbn_upload():
    assert_time_and_transfer("1.9MB.jpg", "gbn", "upload.sh", "storage/")


def test15_3_3mb_gbn_upload():
    assert_time_and_transfer("3.3MB.jpg", "gbn", "upload.sh", "storage/")


def test16_5_3mb_gbn_upload():
    assert_time_and_transfer("5.3MB.jpg", "gbn", "upload.sh", "storage/")
