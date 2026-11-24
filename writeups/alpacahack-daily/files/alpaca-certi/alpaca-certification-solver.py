import re, ssl, sys
# usage: python3 -I alpaca-certification.py HOST PORT   (TLS server, self-signed cert)
host, port = sys.argv[1], int(sys.argv[2])
pem = ssl.get_server_certificate((host, port))
der = ssl.PEM_cert_to_DER_cert(pem)
m = re.search(rb"Alpaca\{[^}]*\}", der)
print(m.group(0).decode() if m else "not found")
