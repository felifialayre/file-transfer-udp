from lib.file_transfer_protocol.ft_protocol import FTProtocol
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.rdt_socket import RDTSocket


class Client:
    def __init__(self, srv_address, socket, logger=NullLogger()):
        self._srv_address = srv_address

        socket.bind(("0.0.0.0", 0))

        logger.log_critical(f"Bound to {socket.getsockname()}")

        self._socket = RDTSocket(socket, logger)
        self._logger = logger

    def upload(self, file_path, file_name, protocol):
        self._handle_file_operation(False, file_path, file_name, protocol)

    def download(self, file_path, file_name, protocol):
        self._handle_file_operation(True, file_path, file_name, protocol)

    def _handle_file_operation(
            self, is_download, file_path, file_name, protocol):
        self._socket.connect(self._srv_address, protocol)

        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} FTP", self._logger.debug, self._logger.mode)

        if FTProtocol.client_handle(
                self._socket,
                file_path,
                file_name,
                is_download,
                logger):
            return

        self._socket.close()
