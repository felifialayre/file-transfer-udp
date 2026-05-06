from lib.file_transfer_protocol.ft_protocol import FTProtocol
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.rdt_socket import RDTSocket


class Client:
    def __init__(self, srv_address, socket, logger=NullLogger()):
        self._srv_address = srv_address

        socket.bind(("0.0.0.0", 0))

        logger.log_critical(f"Bound to {socket.getsockname()}")
        self._logger = logger

        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} SOCKET", self._logger.debug, self._logger.mode)

        self._socket = RDTSocket(socket, logger)

    def upload(self, file_path, file_name, protocol):
        self._logger.log_critical(f"Uploading {file_name} from {file_path}")
        self._handle_file_operation(False, file_path, file_name, protocol)
        self._logger.log_critical(
            f"Finished upload of {file_name} from {file_path}")

    def download(self, file_path, file_name, protocol):
        self._logger.log_critical(f"Downloading {file_name} to {file_path}")
        self._handle_file_operation(True, file_path, file_name, protocol)
        self._logger.log_critical(
            f"Finished download of {file_name} to {file_path}")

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
