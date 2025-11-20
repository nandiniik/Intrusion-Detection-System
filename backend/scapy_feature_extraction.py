from scapy.all import sniff, IP, TCP, UDP, ICMP
import csv

# --- Your confirmed working interface ---
WIFI_INTERFACE = r"\Device\NPF_{A16D5A95-D5A8-4C1E-B218-89052B6B34BB}"

# --- Number of packets to capture ---
PACKET_COUNT = 10

# --- List to store extracted features ---
packet_features = []


# --- Function to extract features from each packet ---
def extract_features(pkt):
    feature = {}

    # Packet length
    feature['length'] = len(pkt)

    # Default values
    feature['src_ip'] = ''
    feature['dst_ip'] = ''
    feature['src_port'] = ''
    feature['dst_port'] = ''
    feature['protocol'] = ''
    feature['flags'] = ''

    # If packet has IP layer
    if IP in pkt:
        feature['src_ip'] = pkt[IP].src
        feature['dst_ip'] = pkt[IP].dst

        # Determine protocol
        if TCP in pkt:
            feature['protocol'] = 'TCP'
            feature['src_port'] = pkt[TCP].sport
            feature['dst_port'] = pkt[TCP].dport
            feature['flags'] = pkt[TCP].flags
        elif UDP in pkt:
            feature['protocol'] = 'UDP'
            feature['src_port'] = pkt[UDP].sport
            feature['dst_port'] = pkt[UDP].dport
        elif ICMP in pkt:
            feature['protocol'] = 'ICMP'

    packet_features.append(feature)
    return feature


# --- Capture packets and extract features ---
print(f"Sniffing {PACKET_COUNT} packets on: {WIFI_INTERFACE}")
packets = sniff(iface=WIFI_INTERFACE, count=PACKET_COUNT)

print("Extracting features...")
for i, pkt in enumerate(packets, 1):
    feat = extract_features(pkt)
    print(f"{i}: {feat}")

# --- Optional: save features to CSV ---
csv_file = '../dataset/packet_features.csv'
keys = ['length', 'src_ip', 'dst_ip', 'src_port', 'dst_port', 'protocol', 'flags']
with open(csv_file, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=keys)
    writer.writeheader()
    writer.writerows(packet_features)

print(f"✅ Features saved to {csv_file}")
