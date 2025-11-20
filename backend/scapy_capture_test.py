from scapy.all import sniff

# # interface we'll use for all captures
# WIFI_INTERFACE = r"\Device\NPF_{A16D5A95-D5A8-4C1E-B218-89052B6B34BB}"


# ✅ Replace this with one of your interfaces (we'll test each)
iface = r"\Device\NPF_{A16D5A95-D5A8-4C1E-B218-89052B6B34BB}"

print(f"Sniffing 10 packets on: {iface}")
packets = sniff(iface=iface, count=10)

for i, pkt in enumerate(packets, 1):
    print(f"{i}: {pkt.summary()}")

print("✅ Capture complete.")

