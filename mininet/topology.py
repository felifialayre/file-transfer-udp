import sys
from time import perf_counter, sleep

from mininet.link import TCLink
from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import OVSController


class LinearTopology(Topo):
    def build(self):
        server_host = self.addHost('server')
        client_host = self.addHost('client')
        s1 = self.addSwitch('s1')

        self.addLink(server_host, s1)
        self.addLink(client_host, s1, loss=10)


def run(client_script, storage, file, protocol, log_mode):
    net = Mininet(topo=LinearTopology(), link=TCLink, controller=OVSController)
    net.start()

    client = net.get('client')
    server = net.get('server')

    server.cmd(f'bash scripts/server.sh {server.IP()} {storage} {log_mode} &')

    start = perf_counter()

    client.cmd(
        f'bash scripts/{client_script} {server.IP()} {file} {protocol} {log_mode}')

    request_time = perf_counter() - start

    sleep(0.1)

    net.stop()
    return request_time


if __name__ == '__main__':
    time = run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    print(f'Time to complete request {time} sec')
