# host_discovery.py
# POX SDN Controller - Host Discovery Service
# Detects hosts joining the network, maintains a host database,
# displays host details, and updates dynamically.

from pox.core import core
from pox.lib.revent import *
from pox.lib.util import dpidToStr
from pox.lib.addresses import IPAddr, EthAddr
import pox.openflow.libopenflow_01 as of
from datetime import datetime

log = core.getLogger()

class HostDiscoveryController(EventMixin):

    def __init__(self):
        # Host database: mac -> {ip, dpid, port, first_seen, last_seen}
        self.host_db = {}
        self.listenTo(core.openflow)
        log.info("=" * 60)
        log.info("   HOST DISCOVERY SERVICE STARTED")
        log.info("=" * 60)

    def _handle_ConnectionUp(self, event):
        """Called when a switch connects to the controller."""
        log.info("[SWITCH CONNECTED] DPID: %s", dpidToStr(event.dpid))

        # Install table-miss flow rule: send all packets to controller
        msg = of.ofp_flow_mod()
        msg.priority = 0
        msg.match = of.ofp_match()  # match everything
        msg.actions.append(of.ofp_action_output(port=of.OFPP_CONTROLLER))
        event.connection.send(msg)
        log.info("[FLOW RULE INSTALLED] Table-miss rule on switch %s",
                 dpidToStr(event.dpid))

    def _handle_PacketIn(self, event):
        """
        Called every time a packet arrives at the controller.
        - Extract MAC, IP, switch DPID, port
        - Register new hosts or update existing ones
        - Flood packet so network stays functional
        """
        packet = event.parsed
        if not packet:
            return

        src_mac = str(packet.src)
        dpid    = dpidToStr(event.dpid)
        in_port = event.port
        now     = datetime.now().strftime("%H:%M:%S")

        # Try to extract IP address
        src_ip = "Unknown"
        
        # Check ARP packet
        arp_pkt = packet.find('arp')
        if arp_pkt:
            src_ip = str(arp_pkt.protosrc)

        # Check IPv4 packet
        ip_pkt = packet.find('ipv4')
        if ip_pkt:
            src_ip = str(ip_pkt.srcip)

        # Ignore broadcast MACs and LLDP
        if src_mac == "ff:ff:ff:ff:ff:ff":
            return

        # ---- HOST DISCOVERY LOGIC ----
        if src_mac not in self.host_db:
            # Brand new host detected!
            self.host_db[src_mac] = {
                'mac'        : src_mac,
                'ip'         : src_ip,
                'dpid'       : dpid,
                'port'       : in_port,
                'first_seen' : now,
                'last_seen'  : now
            }
            log.info("\n*** [NEW HOST DETECTED] ***")
            log.info("  MAC        : %s", src_mac)
            log.info("  IP         : %s", src_ip)
            log.info("  Switch     : %s", dpid)
            log.info("  Port       : %s", in_port)
            log.info("  First Seen : %s", now)
            self._print_all_hosts()

        else:
            # Existing host — update IP if we now know it
            host = self.host_db[src_mac]
            host['last_seen'] = now
            if src_ip != "Unknown" and host['ip'] == "Unknown":
                host['ip'] = src_ip
                log.info("[HOST UPDATED] MAC: %s  IP resolved to: %s",
                         src_mac, src_ip)
                self._print_all_hosts()

        # ---- FORWARD PACKET (flood so network works) ----
        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.in_port = in_port
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        event.connection.send(msg)

    def _print_all_hosts(self):
        """Print the complete host database in a neat table."""
        log.info("\n--- HOST DATABASE (%d hosts) ---", len(self.host_db))
        log.info("%-20s %-15s %-10s %-6s %-10s %-10s",
                 "MAC", "IP", "Switch", "Port", "First", "Last")
        log.info("-" * 75)
        for mac, h in self.host_db.items():
            log.info("%-20s %-15s %-10s %-6s %-10s %-10s",
                     h['mac'], h['ip'], h['dpid'], h['port'],
                     h['first_seen'], h['last_seen'])
        log.info("-" * 75)


def launch():
    """Entry point — POX calls this to start the component."""
    core.registerNew(HostDiscoveryController)

