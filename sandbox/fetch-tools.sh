#!/bin/sh
# Download the sandbox tools that Debian does not package, verify each against a
# pinned hash, and lay them out under /opt/metis-tools for the final image stage.
# Any hash mismatch aborts the build (fail closed). Versions were chosen at least
# two weeks after their release. Runs only in the `fetch` build stage.
set -eu

ARCH="${TARGETARCH:-$(dpkg --print-architecture)}"
OUT=/opt/metis-tools
DL=/tmp/metis-dl
mkdir -p "$OUT/bin" "$OUT/gems" "$DL"

# fetch URL FILE ALGO HASH
fetch() {
  curl --proto '=https' --tlsv1.2 -fsSL --retry 3 --max-time 900 ${CURL_CA:+--cacert "$CURL_CA"} \
    -o "$DL/$2" "$1"
  echo "$4  $DL/$2" | "${3}sum" -c -
}

# --- jadx 1.5.6 (Android/Java decompiler; needs a JRE) ------------------------
fetch https://github.com/skylot/jadx/releases/download/v1.5.6/jadx-1.5.6.zip jadx.zip sha256 \
  545ea2be9c242511bc145755cf4bda2485ade42966e096f8b4d3da2a230e8974
mkdir -p "$OUT/jadx" && unzip -q "$DL/jadx.zip" -d "$OUT/jadx"
chmod 0755 "$OUT/jadx/bin/jadx"
ln -s ../jadx/bin/jadx "$OUT/bin/jadx"

# --- pyinstxtractor (PyInstaller archive extractor), pinned commit -------------
fetch https://raw.githubusercontent.com/extremecoders-re/pyinstxtractor/815d31cf26bc71e62f851b2e549452e7b7c9dd98/pyinstxtractor.py \
  pyinstxtractor.py sha256 94e0b6c9d5151bbeefc7e7452e96e24b396c2dbfcb0348e5f12c4c0865fefe58
install -m 0644 "$DL/pyinstxtractor.py" "$OUT/pyinstxtractor.py"
printf '#!/bin/sh\nexec python3 /opt/metis-tools/pyinstxtractor.py "$@"\n' > "$OUT/bin/pyinstxtractor"

# --- pycdc / pycdas (Python bytecode decompiler), pinned commit ---------------
git clone --quiet https://github.com/zrax/pycdc.git "$DL/pycdc"
git -C "$DL/pycdc" -c advice.detachedHead=false checkout --quiet b4289760970dbc399684f1e155ec6d1ea1cc787e
test "$(git -C "$DL/pycdc" rev-parse HEAD)" = b4289760970dbc399684f1e155ec6d1ea1cc787e
cmake -S "$DL/pycdc" -B "$DL/pycdc/build" -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build "$DL/pycdc/build" --parallel "$(nproc)" >/dev/null
install -m 0755 "$DL/pycdc/build/pycdc" "$DL/pycdc/build/pycdas" "$OUT/bin/"

# --- John the Ripper jumbo (formats and *2john helpers Debian's core build lacks)
JOHN_COMMIT=37bebbe4b6442c8dd3888e5848ef062c0783e9f3
git init --quiet "$DL/john"
git -C "$DL/john" fetch --quiet --depth 1 https://github.com/openwall/john.git "$JOHN_COMMIT"
git -C "$DL/john" -c advice.detachedHead=false checkout --quiet FETCH_HEAD
test "$(git -C "$DL/john" rev-parse HEAD)" = "$JOHN_COMMIT"
# Portable build: no -march=native, because the image may run on another CPU.
(cd "$DL/john/src" && ./configure --disable-native-tests --disable-opencl >/dev/null \
  && make -s clean && make -s -j"$(nproc)" >/dev/null)
mkdir -p "$OUT/john" && cp -a "$DL/john/run" "$OUT/john/"
# The run directory is read-only in the sandbox; send john's writable files to /work.
for f in john.pot john.log john.rec; do ln -sf "/work/$f" "$OUT/john/run/$f"; done
# Jumbo finds john.conf through the path it was started with, so every entry
# point gets a wrapper that execs it by its full path.
for f in "$OUT"/john/run/john "$OUT"/john/run/*2john*; do
  [ -x "$f" ] || continue
  printf '#!/bin/sh\nexec %s "$@"\n' "/opt/metis-tools/john/run/${f##*/}" > "$OUT/bin/${f##*/}"
done

# --- GEF (gdb extension, single file at the 2026.01 tag) ------------------------
fetch https://raw.githubusercontent.com/hugsy/gef/18404074f469c70480aae071fbb77b75a2ed8507/gef.py gef.py sha256 \
  04cdfe961f1e9151933d32cf6b548d9e6a76a1aef8b27c020c575b8d4264ed20
install -m 0644 "$DL/gef.py" "$OUT/gef.py"
printf '#!/bin/sh\nexec gdb-multiarch -q -x /opt/metis-tools/gef.py "$@"\n' > "$OUT/bin/gef"

# --- RsaCtfTool, pinned commit (dependencies come from requirements-tools.txt) ---
RSACTFTOOL_COMMIT=4ffadb014df02988a5325e4bfdf15a92f5dcd044
git init --quiet "$DL/rsactftool"
git -C "$DL/rsactftool" fetch --quiet --depth 1 https://github.com/RsaCtfTool/RsaCtfTool.git "$RSACTFTOOL_COMMIT"
git -C "$DL/rsactftool" -c advice.detachedHead=false checkout --quiet FETCH_HEAD
test "$(git -C "$DL/rsactftool" rev-parse HEAD)" = "$RSACTFTOOL_COMMIT"
mkdir -p "$OUT/rsactftool" && cp -a "$DL/rsactftool/src" "$OUT/rsactftool/"
printf '#!/bin/sh\nPYTHONPATH=/opt/metis-tools/rsactftool/src exec python3 -m RsaCtfTool.main "$@"\n' \
  > "$OUT/bin/RsaCtfTool"

# --- Ruby gems: zsteg, one_gadget, seccomp-tools and their runtime closure -------
while read -r gem sha; do
  [ -n "$gem" ] || continue
  fetch "https://rubygems.org/downloads/$gem.gem" "$gem.gem" sha256 "$sha"
  mv "$DL/$gem.gem" "$OUT/gems/"
done <<'GEMS'
zsteg-0.2.14 761ee35a8512630606946187ed1a3150c6ab30dd5e32cefe48ebb2b874190f6f
iostruct-0.7.0 e93f2ffea3b79a0e1045f0e0bd3f202368d89c53b692878e693cf50603bae49c
zpng-0.4.6 40f4629f7dac4864662fa5cdfe7b410cc4bc8e72e271d39551f084291e64246e
rainbow-3.1.1 039491aa3a89f42efa1d6dec2fc4e62ede96eb6acd95e52f1ad581182b79bc6a
prime-0.1.4 4d755ebf7c2994a6f3a3fee0d072063be3fff2d4042ebff6cd5eebd4747a225e
forwardable-1.4.0 f1cd40cc9812937980e1c76f1aa053660990a7c9b6a98fc37d945468afcce838
singleton-0.3.0 83ea1bca5f4aa34d00305ab842a7862ea5a8a11c73d362cb52379d94e9615778
one_gadget-2.1.1 198b16f086f3acf52b48452d3c346f1654d9a265339c51c92c3347f5ee44177b
elftools-2.2.0 86e17d54bf3b89a234e9265946f591ee35bc2ca5b6357ab23ee7158d8c1c32d9
bindata-3.0.1 e97a826a12f6e7c5847e983e5826f277d61035317d352ec339b079537f2fa466
logger-1.7.0 196edec7cc44b66cfb40f9755ce11b392f21f7967696af15d274dde7edff0203
seccomp-tools-1.7.1 da5712642fc851975096987d8779c651dadd22b706ce7d5b58190ab897a2d60c
racc-1.8.1 4a7f6929691dbec8b5209a0b373bc2614882b55fc5d2e447a21aaa691303d62f
GEMS

# --- Architecture-specific binaries (amd64 and arm64 only) ---------------------
case "$ARCH" in
  amd64)
    PWNDBG=x86_64 PWNDBG_SHA=17049a23ba8cbcf4780c4bc9b4aeb519f2801ceabe7304b55d3d622acca03b8c
    HAYABUSA=lin-x64-gnu HAYABUSA_SHA=1007c43c9d03473c796c395d4d43d71c3fb34d160d5fbe99134df556934464f1
    DOTNET=x64 DOTNET_SHA=a90177d75bc891f71aa814dde3bcf76a356f5a506824669f1891754457954a3d13b72f3ca04c98fa0fe588514a5a781f8a87b17930ee802105c14f9edb28318a ;;
  arm64)
    PWNDBG=arm64 PWNDBG_SHA=e9be66991de166f6f48b7a63ebb7d43092891c9a65f3a62e436957e7a85002b3
    HAYABUSA=lin-aarch64-gnu HAYABUSA_SHA=c7c4970ed14f73e101c7782350693c53b57fac3d30bbeae46a2af3ae5fa2c98a
    DOTNET=arm64 DOTNET_SHA=e2e8b907d9eb6c239cccf5c1fe67fd9a72c56fddccedca9ba41c8a53ff034293b335fdd9f7ab504f09bf7b3f165e0d14e34fc9ea1f06cc0e86d0dfb06d274b6a ;;
  *)
    HAYABUSA= ;;
esac

if [ -z "$HAYABUSA" ]; then
  echo "METIS: pwndbg, hayabusa and ilspycmd have no $ARCH build; skipped"
else
# pwndbg 2026.10.28 portable build (bundles its own gdb and Python)
fetch "https://github.com/pwndbg/pwndbg/releases/download/2026.10.28/pwndbg_2026.10.28_$PWNDBG-portable.tar.xz" \
  pwndbg.tar.xz sha256 "$PWNDBG_SHA"
mkdir -p "$OUT/pwndbg-dist" && tar -xJf "$DL/pwndbg.tar.xz" -C "$OUT/pwndbg-dist"
PWNDBG_BIN="$(find "$OUT/pwndbg-dist" -path '*/bin/pwndbg' -type f | head -1)"
test -n "$PWNDBG_BIN"
printf '#!/bin/sh\nexec %s "$@"\n' "/opt/metis-tools/${PWNDBG_BIN#"$OUT"/}" > "$OUT/bin/pwndbg"


# hayabusa 4.4.0 (Windows event log triage; the release zip bundles its rules)
fetch "https://github.com/Yamato-Security/hayabusa/releases/download/v4.4.0/hayabusa-4.4.0-$HAYABUSA.zip" \
  hayabusa.zip sha256 "$HAYABUSA_SHA"
mkdir -p "$OUT/hayabusa" && unzip -q "$DL/hayabusa.zip" -d "$OUT/hayabusa"
mv "$OUT/hayabusa/hayabusa-4.4.0-$HAYABUSA" "$OUT/hayabusa/hayabusa"
chmod 0755 "$OUT/hayabusa/hayabusa"
ln -s ../hayabusa/hayabusa "$OUT/bin/hayabusa"

# ilspycmd 11.1.0.9782 (.NET decompiler) on the .NET 10.0.15 runtime, no SDK
fetch "https://builds.dotnet.microsoft.com/dotnet/Runtime/10.0.15/dotnet-runtime-10.0.15-linux-$DOTNET.tar.gz" \
  dotnet.tar.gz sha512 "$DOTNET_SHA"
mkdir -p "$OUT/dotnet" && tar -xzf "$DL/dotnet.tar.gz" -C "$OUT/dotnet"
fetch https://api.nuget.org/v3-flatcontainer/ilspycmd/11.1.0.9782/ilspycmd.11.1.0.9782.nupkg ilspycmd.nupkg sha512 \
  17b0a5bbfad858fb7d7c29432f3660597234376fd1b78e2de6d3ae90e61466dd6d23c930653098f3311956022bede4e425086e645256e9127c1f34429709c842
mkdir -p "$OUT/ilspycmd" && unzip -q "$DL/ilspycmd.nupkg" 'tools/net10.0/any/*' -d "$OUT/ilspycmd"
printf '#!/bin/sh\nexec /opt/metis-tools/dotnet/dotnet /opt/metis-tools/ilspycmd/tools/net10.0/any/ilspycmd.dll "$@"\n' \
  > "$OUT/bin/ilspycmd"
fi

chmod 0755 "$OUT"/bin/*
rm -rf "$DL"
