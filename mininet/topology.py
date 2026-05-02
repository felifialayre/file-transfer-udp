import sys
from time import perf_counter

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


def run(client_script, file):
    net = Mininet(topo=LinearTopology(), link=TCLink, controller=OVSController)
    net.start()

    client = net.get('client')
    server = net.get('server')

    server.cmd(f'bash scripts/server.sh {server.IP()} 35000 &')
    #server.cmd(f'python3 src/start-server.py -H {server.IP()} -p 35000 -s storage/')

    start = perf_counter()

    client.cmd(f'bash scripts/{client_script} {server.IP()} 35000 {file}')
    #client.cmd(f'python3 src/upload.py -H {server.IP()} -p 35000 -s data/ -n 5MB.jpg -r gbn')

    request_time = perf_counter() - start

    net.stop()
    return request_time


if __name__ == '__main__':
    time = run(sys.argv[1], sys.argv[2])
    print(f'Time to complete request {time} sec')
