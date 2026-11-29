#!/bin/sh
# 1 接続 = 1 インスタンス。接続ごとに起動時の乱数が変わる。
# 異常な入力ではマイコンがフォルトして再起動する。socat の EXEC から呼ばれる。
set -eu
FW=/opt/relay/fw.bin
TMP=$(mktemp /dev/shm/relay.XXXXXX)
trap 'rm -f "$TMP"' EXIT
cp "$FW" "$TMP"
SZ=$(wc -c < "$TMP")
# 末尾 4 バイトに乱数を書く(接続ごとに初期状態を変える)
dd if=/dev/urandom of="$TMP" bs=1 count=4 seek=$((SZ - 4)) conv=notrunc 2>/dev/null
exec qemu-system-arm -M mps2-an385 -nographic -monitor none -serial stdio -kernel "$TMP"
