# syntax=docker/dockerfile:1
# METIS dynamic-analysis sandbox image.
#
# Build for the host CPU (the default). Targets for another architecture, such
# as x86-64 binaries on Apple Silicon, run through QEMU user-mode with the cross
# libc below and are debugged with gdb-multiarch via QEMU's gdb stub, because
# ptrace is unavailable under Rosetta/QEMU translation.
#
# Build with `.venv/bin/metis sandbox build`; METIS records the resulting
# immutable image ID and refuses mutable tags. The container is started with no
# network, a read-only root, no capabilities and an unprivileged user, so the
# tools below are only available to challenge programs inside that boundary.
FROM debian:trixie-slim

ARG DEBIAN_FRONTEND=noninteractive
# Required everywhere. Architecture-dependent extras (ltrace is not packaged for
# arm64 in Debian; cross libcs vary) are optional and reported when missing.
# The C++/GCC runtime cross packages let QEMU run x86-64/i386 C++, Rust and
# pthread binaries (libstdc++.so.6, libgcc_s.so.1); steghide, 7z and pdftotext
# cover common forensics artifacts.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-pip python3-dev gcc libc6-dev \
      gdb gdb-multiarch strace file binutils patchelf \
      libc6-dbg qemu-user ca-certificates \
      steghide p7zip-full poppler-utils xxd \
      tshark libimage-exiftool-perl binwalk sqlite3 \
 && for pkg in ltrace libc6-amd64-cross libc6-i386-cross libc6-arm64-cross libc6-armhf-cross \
               libstdc++6-amd64-cross libgcc-s1-amd64-cross libstdc++6-i386-cross libgcc-s1-i386-cross \
               libstdc++6 libgcc-s1; do \
      apt-get install -y --no-install-recommends "$pkg" \
        || echo "METIS: optional package $pkg unavailable on $(dpkg --print-architecture)"; \
    done \
 && rm -rf /var/lib/apt/lists/*

# pwntools for local exploit development inside the sandbox (script mode).
# `metis sandbox build --ca-cert PATH` passes a TLS-intercepting proxy's CA as a
# build secret: pip trusts it for this step only, and it never enters a layer.
RUN --mount=type=secret,id=proxy_ca,required=false \
    if [ -s /run/secrets/proxy_ca ]; then \
      cat /etc/ssl/certs/ca-certificates.crt /run/secrets/proxy_ca > /tmp/metis-ca.pem; \
      export PIP_CERT=/tmp/metis-ca.pem; \
    fi \
 && pip3 install --no-cache-dir --break-system-packages "pwntools>=4.12" "numpy>=2.0,<3" "pycryptodome>=3.20" "sympy>=1.13" "z3-solver>=4.13" "scapy>=2.5" "pymodbus>=3.6" "aiocoap>=0.4.7" \
 && rm -f /tmp/metis-ca.pem \
 && python3 -c "import pwn, Crypto, sympy, z3, scapy, pymodbus, aiocoap" \
 && mkdir -p /work && chmod 1777 /work

ENV PWNLIB_NOTERM=1 LANG=C.UTF-8
USER 65534:65534
WORKDIR /work
