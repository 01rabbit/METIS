"""Send a file's bytes to the socket (stdout), then copy replies to stderr."""
import sys, select, time
data = open(sys.argv[1], 'rb').read()
sys.stdout.buffer.write(data); sys.stdout.flush()
end = time.time() + float(sys.argv[2] if len(sys.argv) > 2 else 15)
while time.time() < end:
    r, _, _ = select.select([sys.stdin], [], [], 0.5)
    if r:
        chunk = sys.stdin.buffer.read1(65536)
        if not chunk: break
        sys.stderr.buffer.write(chunk); sys.stderr.flush()
