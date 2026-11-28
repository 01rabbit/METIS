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
#
# Every tool that does not come from Debian is pinned by hash: PyPI packages in
# requirements-tools.txt (pip --require-hashes) and the downloads in
# fetch-tools.sh (sha256/sha512, git commit IDs). A mismatch fails the build.

# --- fetch: download and verify non-Debian tools, build pycdc -----------------
FROM debian:trixie-slim AS fetch
ARG DEBIAN_FRONTEND=noninteractive
ARG TARGETARCH
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip xz-utils git cmake g++ make \
      libssl-dev zlib1g-dev libbz2-dev libgmp-dev pkg-config \
 && rm -rf /var/lib/apt/lists/*
COPY fetch-tools.sh /tmp/fetch-tools.sh
RUN --mount=type=secret,id=proxy_ca,required=false \
    if [ -s /run/secrets/proxy_ca ]; then \
      cat /etc/ssl/certs/ca-certificates.crt /run/secrets/proxy_ca > /tmp/metis-ca.pem; \
      export CURL_CA=/tmp/metis-ca.pem GIT_SSL_CAINFO=/tmp/metis-ca.pem; \
    fi \
 && TARGETARCH="$TARGETARCH" sh /tmp/fetch-tools.sh \
 && rm -f /tmp/metis-ca.pem

# --- final image ---------------------------------------------------------------
FROM debian:trixie-slim

ARG DEBIAN_FRONTEND=noninteractive
# Required everywhere. Architecture-dependent extras (ltrace is not packaged for
# arm64 in Debian; cross libcs vary) are optional and reported when missing.
# The C++/GCC runtime cross packages let QEMU run x86-64/i386 C++, Rust and
# pthread binaries (libstdc++.so.6, libgcc_s.so.1); steghide, 7z and pdftotext
# cover common forensics artifacts. The later groups come from the tools the
# reference cards (knowledge/reference) lean on most:
# - disk and memory images: sleuthkit (fls/icat/mmls), unsquashfs, qemu-img (VHD)
# - rev/pwn: upx, a JRE for jadx, ruby for one_gadget/seccomp-tools/zsteg
# - cracking and crypto: gmpy2, and PARI/GP and fpylll for the lattice and
#   number-theory work Sage is usually used for. John the Ripper is the jumbo
#   build from the fetch stage. hashcat stays on the host (setup.py --host-tools):
#   its OpenCL kernel build needs more than the 512 MB a standard run gets.
# - stego, QR, OCR, audio: pngcheck, zbarimg, tesseract, ffmpeg, sox, multimon-ng
# - documents and malware: yara (oletools and volatility3 come from PyPI below)
# - carving and capture files: foremost, tcpdump; archives: unzip, zip
# - Python for programming tasks: Pillow (Debian) and requests (PyPI below)
# - pwn: checksec (optional package; pwntools also provides it) and ROPgadget
#   (a pwntools dependency); GEF and pwndbg come from the fetch stage
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-pip python3-dev gcc libc6-dev make \
      gdb gdb-multiarch strace file binutils patchelf \
      libc6-dbg qemu-user ca-certificates \
      steghide p7zip-full poppler-utils xxd \
      tshark libimage-exiftool-perl binwalk sqlite3 \
      sleuthkit squashfs-tools qemu-utils \
      upx-ucl default-jre-headless ruby ruby-dev \
      python3-gmpy2 pari-gp python3-fpylll \
      pngcheck zbar-tools tesseract-ocr ffmpeg sox multimon-ng yara \
      foremost tcpdump unzip zip python3-pil python3-capstone \
 && for pkg in stegseek checksec \
               ltrace libc6-amd64-cross libc6-i386-cross libc6-arm64-cross libc6-armhf-cross \
               libstdc++6-amd64-cross libgcc-s1-amd64-cross libstdc++6-i386-cross libgcc-s1-i386-cross \
               libstdc++6 libgcc-s1; do \
      apt-get install -y --no-install-recommends "$pkg" \
        || echo "METIS: optional package $pkg unavailable on $(dpkg --print-architecture)"; \
    done \
 && rm -rf /var/lib/apt/lists/*

# pwntools for local exploit development inside the sandbox (script mode), then
# the hash-pinned analysis packages (volatility3, oletools and their closure).
# `metis sandbox build --ca-cert PATH` passes a TLS-intercepting proxy's CA as a
# build secret: pip trusts it for this step only, and it never enters a layer.
COPY requirements-tools.txt /tmp/requirements-tools.txt
RUN --mount=type=secret,id=proxy_ca,required=false \
    if [ -s /run/secrets/proxy_ca ]; then \
      cat /etc/ssl/certs/ca-certificates.crt /run/secrets/proxy_ca > /tmp/metis-ca.pem; \
      export PIP_CERT=/tmp/metis-ca.pem; \
    fi \
 && pip3 install --no-cache-dir --break-system-packages "pwntools>=4.12" "numpy>=2.0,<3" "pycryptodome>=3.20" "sympy>=1.13" "z3-solver>=4.13" "scapy>=2.5" "pymodbus>=3.6" "aiocoap>=0.4.7" \
 && pip3 install --no-cache-dir --break-system-packages --require-hashes -r /tmp/requirements-tools.txt \
 && rm -f /tmp/metis-ca.pem /tmp/requirements-tools.txt \
 && python3 -c "import pwn, Crypto, sympy, z3, scapy, pymodbus, aiocoap, gmpy2, fpylll, volatility3, oletools" \
 && mkdir -p /work && chmod 1777 /work

# Hash-verified downloads from the fetch stage; gems install offline from the
# verified .gem files (racc builds a small C extension).
COPY --from=fetch /opt/metis-tools /opt/metis-tools
RUN gem install --local --no-document --ignore-dependencies /opt/metis-tools/gems/*.gem \
 && rm -rf /opt/metis-tools/gems \
 && ln -s /opt/metis-tools/bin/* /usr/local/bin/ \
 && for t in pycdc pycdas pyinstxtractor jadx zsteg one_gadget seccomp-tools vol olevba gp john zip2john \
           gef RsaCtfTool ROPgadget checksec foremost tcpdump unzip; do \
      command -v "$t" >/dev/null || { echo "METIS: $t missing from the image"; exit 1; }; \
    done \
 && one_gadget --version && seccomp-tools --version && jadx --version && john --list=build-info | head -1 && RsaCtfTool --help >/dev/null \
 && python3 -c "import PIL, requests, tqdm"

# Debian's python3-capstone (5.x, installed above) now satisfies pwntools, so pip no longer
# pulls the capstone 6 alpha, whose renamed CS_ARCH_ARM64 broke binwalk and ROPgadget on
# AArch64. The wrapper keeps binwalk on Debian's capstone even if pip changes its choice.
RUN printf '#!/bin/sh\nPYTHONPATH=/usr/lib/python3/dist-packages exec python3 /usr/bin/binwalk "$@"\n' \
      > /usr/local/bin/binwalk \
 && chmod 0755 /usr/local/bin/binwalk \
 && binwalk --help >/dev/null \
 && python3 -c "import pwn, capstone; print('pwntools capstone', capstone.__version__)"

# john, dotnet and other tools expect a writable home; /work is the only
# writable place in a run. john reads the home from /etc/passwd rather
# than $HOME, so the run user's passwd entry points there too (it was
# /nonexistent). Globalization-invariant mode lets .NET run without ICU.
RUN usermod -d /work nobody && test "$(getent passwd 65534 | cut -d: -f6)" = /work
ENV PWNLIB_NOTERM=1 LANG=C.UTF-8 HOME=/work DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 \
    DOTNET_CLI_TELEMETRY_OPTOUT=1
USER 65534:65534
WORKDIR /work
