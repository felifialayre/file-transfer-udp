from lib.client.client import Client
from lib.communication.protocol import Protocol


def main():
    file_path = "tests/data/"
    file_name = "20kb.bin"
    sv_address = "127.0.0.1"
    sv_port = 35000
    protocol = Protocol.SAW

    client = Client(sv_address, sv_port)
    client.download(file_path, file_name, protocol)

    return


if __name__ == "__main__":
    main()
