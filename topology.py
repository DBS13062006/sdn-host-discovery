# topology.py
# Mininet topology for Host Discovery Service
# 2 switches, 4 hosts, connects to POX controller

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.topo import Topo
from mininet.log import setLogLevel, info
from mininet.cli import CLI
import time

class HostDiscoveryTopo(Topo):
    def build(self):
        # Add 2 switches
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')

        # Add 4 hosts
        h1 = self.addHost('h1', ip='10.0.0.1/24')
        h2 = self.addHost('h2', ip='10.0.0.2/24')
        h3 = self.addHost('h3', ip='10.0.0.3/24')
        h4 = self.addHost('h4', ip='10.0.0.4/24')

        # Connect hosts to switches
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s2)
        self.addLink(h4, s2)

        # Connect the 2 switches together
        self.addLink(s1, s2)

def run():
    setLogLevel('info')
    topo = HostDiscoveryTopo()

    net = Mininet(
        topo=topo,
        controller=RemoteController('c0', ip='127.0.0.1', port=6633),
        switch=OVSSwitch
    )

    net.start()
    info("\n*** Network Started ***\n")
    info("Topology: s1(h1,h2) -- s2(h3,h4)\n")
    info("Controller: POX running on 127.0.0.1:6633\n\n")

    # Wait for switches to connect to controller
    time.sleep(3)

    # SCENARIO 1: Trigger host discovery via pingall
    info("\n*** SCENARIO 1: pingall - triggers host discovery ***\n")
    net.pingAll()
    time.sleep(2)

    # SCENARIO 2: Cross-switch ping h1 -> h4
    info("\n*** SCENARIO 2: Cross-switch ping h1 -> h4 ***\n")
    h1 = net.get('h1')
    result = h1.cmd('ping -c 4 10.0.0.4')
    info(result)

    # Open CLI for manual testing
    info("\n*** CLI Ready - run your own tests ***\n")
    info("Try: pingall, iperf h1 h3, h2 ping h3\n")
    CLI(net)

    net.stop()

if __name__ == '__main__':
    run()
