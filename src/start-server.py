from lib.logging.logger import Logger
from lib.server.server import Server


def main():
    address = "127.0.0.1"
    port = 35000
    storage_path = "data/"
    logger = Logger(log_id="SERVER", debug=True)

    server = Server(address, port, storage_path, logger)
    server.start()


if __name__ == "__main__":
    main()
