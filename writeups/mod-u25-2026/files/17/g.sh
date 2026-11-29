cd /work && python3 -c "import zipfile;zipfile.ZipFile('$METIS_TARGET').extractall('/work/x')" && chmod +x /work/x/himorogi
cat > /work/g.gdb <<'G'
set pagination off
break *0x40171b
run
x/2gx 0x4a50d0
set {long}0x4a50d8 = -4
break *0x4017d2
continue
x/gx 0x4a50d0
G
timeout 60 gdb -batch -x /work/g.gdb /work/x/himorogi 2>&1 | tail -15
