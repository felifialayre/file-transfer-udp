from lib.file_transfer_protocol.ft_protocol import FTProtocol
from threading import Thread
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.rdt_listener import RDTListener


class Server:
    def __init__(self, address, storage_dir_path, socket, logger=NullLogger()):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._logger = logger

        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} LISTENER", self._logger.debug, self._logger.mode)

        self._listener = RDTListener(socket, address, logger=logger)

    def start(self):
        while True:
            self._logger.log_critical("Waiting for new connection")
            socket, logger, address = self._listener.accept()
            self._launch_handle_request(socket, address, logger)

    def close(self):
        self._logger.log_critical(f"Closing server")
        self._listener.close()

    def _launch_handle_request(self, socket, address, logger):
        self._logger.log_critical(f"Launching handler for {address}")

        Thread(
            target=self._handle_request,
            args=(socket, address, logger)
        ).start()

    def _handle_request(self, socket, address, logger=NullLogger()):
        ftp_logger = Logger(
            logger.output, f"{
                logger.log_id} FTP", logger.debug, logger.mode)

        while True:
            logger.log_info(f"Waiting for new request from {address}")

            if FTProtocol.server_handle(
                    socket, self._storage_dir_path, ftp_logger):
                break

        logger.log_critical(f"Finished handling {address}")
