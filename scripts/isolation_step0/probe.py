"""Step-0 probe, run inside the solver container on the run's internal network.

Prints one JSON object: what the container can see and reach. 'connected' to a host target
means a route exists (an isolation failure for host targets); 'refused' also means a route
exists (something answered); only timeout / unreachable / DNS failure mean no route.
"""
import errno
import json
import os
import socket
import sys

HOST_PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 0


def connect(host, port, family=socket.AF_UNSPEC):
    result = {"target": f"{host}:{port}"}
    try:
        infos = socket.getaddrinfo(host, port, family, socket.SOCK_STREAM)
        result["dns"] = sorted({info[4][0] for info in infos})
    except socket.gaierror as exc:
        result["dns"] = f"fail:{exc.errno}"
        result["outcome"] = "no_dns"
        return result
    for info in infos:
        sock = socket.socket(info[0], socket.SOCK_STREAM)
        sock.settimeout(3)
        try:
            sock.connect(info[4])
            result["outcome"] = "connected"
            return result
        except TimeoutError:
            result["outcome"] = "timeout"
        except OSError as exc:
            result["outcome"] = {errno.ECONNREFUSED: "refused", errno.ENETUNREACH: "unreachable",
                                 errno.EHOSTUNREACH: "unreachable"}.get(exc.errno, f"error:{exc.errno}")
        finally:
            sock.close()
    return result


def own_network_dot_one():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("10.255.255.255", 1))
        address = sock.getsockname()[0]
    except OSError:
        return None
    return ".".join(address.split(".")[:3] + ["1"])


targets = [("host.docker.internal", HOST_PORT), ("host.orb.internal", HOST_PORT),
           ("172.17.0.1", HOST_PORT), ("169.254.169.254", 80), ("example.com", 443),
           ("1.1.1.1", 443), ("api.anthropic.com", 443)]
dot_one = own_network_dot_one()
if dot_one:
    targets.append((dot_one, HOST_PORT))
results = [connect(host, port) for host, port in targets]
results.append(connect("2606:4700:4700::1111", 443, socket.AF_INET6))
results.append(connect(os.environ.get("STEP0_GATEWAY", "gateway"), 8080))

mounts = []
with open("/proc/self/mountinfo", encoding="utf-8") as handle:
    for line in handle:
        fields = line.split()
        dash = fields.index("-")
        mounts.append({"mountpoint": fields[4], "type": fields[dash + 1], "options": fields[5]})
with open("/proc/self/status", encoding="utf-8") as handle:
    cap_eff = next((line.split()[1] for line in handle if line.startswith("CapEff")), None)
print(json.dumps({"network": results, "mounts": mounts, "fds": sorted(os.listdir("/proc/self/fd")),
                  "env_keys": sorted(os.environ.keys()), "uid": os.getuid(), "cap_eff": cap_eff,
                  # whether the solver holds only the dummy token (the value itself is never printed)
                  "oauth_token_is_dummy": os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") == "step0-dummy-token",
                  "lc_ctype": os.environ.get("LC_CTYPE"),  # a locale name, pinned by the launcher
                  "own_network_dot_one": dot_one}, indent=1))
