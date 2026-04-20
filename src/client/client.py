from socket import AF_INET, SOCK_DGRAM, socket as skt

from src.communication.hs_packet import HSPacket


class Client:
    def __init__(self, srv_address, srv_port, file_path, protocol):
        self._srv_address = srv_address
        self._srv_port = srv_port
        self._socket = skt(AF_INET, SOCK_DGRAM)
        self._socket.bind(("0.0.0.0", 0))
        self.protocol = protocol
        self.file_path = file_path

    def handshake(self):
        self._socket.sendto(HSPacket.hi_packet(self.mtu, self.protocol), self._socket)
        while True:
            packet, (address, port) = self._socket.recvfrom()

            if address != self._srv_address or port != self._srv_port:
                continue







    def upload(self):
        self._handshake()


    def download(self):
        self._handshake()


    def connect(self, local_ip_addr, local_port, server_ip_addr, server_port):
        pass
