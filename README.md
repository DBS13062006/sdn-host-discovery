# SDN Host Discovery Service

## Problem Statement
Automatically detect and maintain a list of hosts in the SDN network.
Detect host join events, maintain a host database, display host details,
and update dynamically using POX SDN controller and Mininet.

## Topology
- 2 OVS Switches (s1, s2)
- 4 Hosts: h1(10.0.0.1), h2(10.0.0.2), h3(10.0.0.3), h4(10.0.0.4)
- s1 connects h1, h2 | s2 connects h3, h4 | s1-s2 linked

## Setup
1. Install Mininet: sudo apt install mininet -y
2. Install POX: git clone https://github.com/noxrepo/pox
3. Clone this repo: git clone https://github.com/DBS13062006/sdn-host-discovery
4. Copy controller: cp host_discovery.py ~/pox/pox/forwarding/

## Execution
Terminal 1 (POX Controller):
cd ~/pox
python3 pox.py forwarding.host_discovery

Terminal 2 (Mininet):
sudo python3 topology.py

## Expected Output
- Controller logs every new host: MAC, IP, Switch DPID, Port, Timestamp
- Host database updates dynamically as hosts communicate
- pingall shows 0% packet loss across all hosts

## Test Scenarios
1. pingall - triggers discovery of all 4 hosts simultaneously
2. Cross-switch ping h1 to h4 - inter-switch traffic, dynamic IP resolution

## Evaluation Evidence
- Flow tables: sudo ovs-ofctl dump-flows s1
- Throughput: iperf h1 h3 inside Mininet CLI
- Packet capture: Wireshark on s1-eth1, filter arp

## References
1. POX Wiki - https://noxrepo.github.io/pox-doc/html/
2. Mininet Walkthrough - https://mininet.org/walkthrough/
3. OpenFlow 1.0 Spec - https://opennetworking.org
4. Mininet GitHub - https://github.com/mininet/mininet

## Proof of Execution

### 1. pingall Result (0% Packet Loss)
This screenshot shows the Mininet `pingall` output confirming successful connectivity across all hosts with 0% packet loss.

![pingall result showing 0% packet loss](screenshots/s1.png)

### 2. iperf Throughput Test (h1 to h3)
This screenshot captures the `iperf` throughput test result between host h1 and host h3.

![iperf throughput test between h1 and h3](screenshots/s2.png)

### 3. OVS Flow Tables (s1 and s2)
This screenshot shows `ovs-ofctl dump-flows` output for switches s1 and s2.

![ovs-ofctl dump-flows showing flow tables of s1 and s2](screenshots/s3.png)

### 4. Wireshark ARP Capture (s1-eth1)
This screenshot shows ARP packet capture in Wireshark on the s1-eth1 interface.

![Wireshark ARP packet capture on s1-eth1 interface](screenshots/s4.png)
