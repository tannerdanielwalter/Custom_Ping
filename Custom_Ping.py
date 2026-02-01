import sys
import socket
import ipaddress
import time  # For calculating round trip time
from impacket import ImpactPacket

def pinger():
    target_ip = input("Enter the IP address to ping: ").strip()

    try:
        ipaddress.ip_address(target_ip)
    except ValueError:
        print(f"Error: '{target_ip}' is not a valid IP address.")
        return

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
    except PermissionError:
        print("\nPermission Denied! Run with sudo")
        sys.exit(1)

    # Construct the ICMP Echo Request
    echo_request = ImpactPacket.ICMP()
    echo_request.set_icmp_type(echo_request.ICMP_ECHO)
    echo_request.set_icmp_id(0x1234)
    echo_request.set_icmp_seq(1)
    echo_request.contains(ImpactPacket.Data(b"ImpacketTimer"))

    print(f"Pinging {target_ip}...")

    # Record the start time
    start_time = time.time()

    try:
        s.sendto(echo_request.get_packet(), (target_ip, 0))
        
        s.settimeout(3.0)
        data, addr = s.recvfrom(1024)
        
        # Record the end time immediately upon receiving data
        end_time = time.time()

        # Calculate duration in milliseconds
        # Formula: (End - Start) * 1000
        rtt = (end_time - start_time) * 1000

        icmp_reply = ImpactPacket.ICMP(data[20:])
        
        if icmp_reply.get_icmp_type() == 0:
            print(f"Success! Reply from {addr[0]}: bytes=64 time={rtt:.2f}ms")
        else:
            print(f"Received ICMP Type {icmp_reply.get_icmp_type()}")
            
    except socket.timeout:
        print("Request timed out.")
    finally:
        s.close()

if __name__ == "__main__":
    pinger()
