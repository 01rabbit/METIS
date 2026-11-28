# 道具の対応表（参照カードに出てくる道具を、METIS で何を使うかに読み替える）

`knowledge/reference/` のカードは、公開 writeup の手順をそのまま書いているので、Autopsy や Burp のような GUI ツールや、ネットワークに出るツールの名前が出てくる。METIS ではそれぞれ次のものを使う。導入済みかは `metis doctor` の `sandbox.capabilities`（サンドボックス）と `host_network_tools`（ホスト）で確かめる。

どこで動かすかは 3 つに分かれる。

- **METIS のコマンド**：`metis codex tool`（artifact tools）、`metis web request`、`metis remote ...`。接続先の許可（grant）と記録は METIS が受け持つ。
- **サンドボックス**：`metis sandbox run RUN NAME --mode script --interpreter sh --script s.sh`。ネットワークなし、メモリ 512MB、出力は `/work`。問題のプログラムを動かしてよいのはここだけ。
- **ホスト**：`scripts/setup.py --host-tools` で入れたもの。Claude Code の Bash サンドボックスの中から使えるのは、オフラインで動くものだけ。ネットワークに出るものは、参加者が自分の端末で動かす。

## Forensics

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| file、strings、xxd、binwalk | artifact tools の `overview`、`strings`、`hex`、`carve`、サンドボックスの `binwalk -e` |
| Autopsy、FTK Imager | サンドボックスの sleuthkit（`mmls`、`fls -r -o OFFSET`、`icat`）。VHD/VMDK は `qemu-img convert -O raw` で変換してから使う。SquashFS は `unsquashfs` |
| foremost、photorec | サンドボックスの `foremost`、artifact tools の `carve` |
| Volatility 2/3 | サンドボックスの `vol --offline -f FILE windows.pslist` など。シンボルはダウンロードできない |
| exiftool | artifact tools の `image`、サンドボックスの `exiftool` |
| zsteg、steghide、stegseek、stegsolve | サンドボックスの `zsteg -a`、`steghide`、`stegseek FILE /opt/metis-tools/john/run/password.lst`。ビットプレーンは artifact tools の `image_lsb`。RGBA の画像は R、G、B だけを行順・上位ビット先に読む（アルファを混ぜると見落とす。2026-11-28 のリハーサルで実際に見落とした）。画像が複数あれば、全部から部品を集める |
| pngcheck | サンドボックスの `pngcheck -v` |
| Audacity、Sonic Visualiser（スペクトログラム） | サンドボックスの `sox in.wav -n spectrogram -o /work/s.png`。画像は人が目で確認する。ホストの GUI 版は人が使う |
| DTMF やモールスのデコーダ | サンドボックスの `multimon-ng -a DTMF -t wav`（`MORSE_CW` も使える）、artifact tools の `wav` |
| QR リーダー、zbar | サンドボックスの `zbarimg` |
| OCR | サンドボックスの `tesseract` |
| olevba、oletools | サンドボックスの `olevba` |
| pdf-parser、pdftotext | artifact tools の `pdf_text`、サンドボックスの `pdftotext` |
| fcrackzip、bkcrack、pkcrack | ZipCrypto の既知平文攻撃は artifact tools の `zipcrypto_attack`。パスワードの辞書攻撃はサンドボックスの `zip2john` と `john` |

## Network

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| Wireshark、tshark、NetworkMiner | artifact tools の `pcap`、`pcap_streams`、`http_objects`、`dns`、`tls_decrypt`。細かい絞り込みにはサンドボックスかホストの `tshark -r` |
| tcpdump | サンドボックスかホストの `tcpdump -r` |
| nc、telnet | `metis remote grant` してから `metis remote exchange`、`pipe` または `connect` |
| coap-client、Copper | `metis remote grant ... --udp` してから `metis remote coap`（`.well-known/core` の一覧と Block2 の分割転送に対応） |
| snmpwalk、snmpget、onesixtyone | `metis remote grant ... --udp` してから `metis remote snmp OID --walk --community C`。コミュニティ名は `public`、`private` と問題文の語を順に試す |
| dig（UDP の問い合わせ） | `metis remote udp --hex`。AXFR は TCP なので `metis remote exchange` を使う |
| mosquitto_sub、MQTT クライアント | MQTT は TCP の 1883 番。`metis remote exchange` か `pipe` でパケットを組み立てる。ホストの `mosquitto_sub` は参加者の端末で使う |
| nmap | 参加者が自分の端末で、許可された対象だけに、範囲と速度を絞って実行する |
| Tunnelblick、OpenVPN | 参加者が接続する。大会の指定が 2.6 系なら、Tunnelblick の接続設定で OpenVPN 2.6 を選ぶ |

## Web

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| Burp Suite、ブラウザの開発者ツール | `metis web request`（ヘッダ、フォーム、Cookie を指定でき、`--batch` で一括送信）。Burp は人が使う |
| curl | `metis web request` |
| sqlmap | まず `metis web request --batch` で手作業の注入を試す。sqlmap は参加者が自分の端末で、`--batch` を付けて対象を絞って実行する |
| ffuf、gobuster、dirsearch | `metis web request --batch` で小さな辞書を当てる。大きな探索は参加者の端末で行う |
| jwt_tool | ホストの `.venv/bin/jwt_tool TOKEN -C -d WORDLIST`（鍵の辞書攻撃）、`-X a`（alg:none）。どちらもオフラインで動く。中身の確認は inline tools の `jwt_decode` |
| CyberChef | inline tools（base64、xor、rot13、zlib など）。ホストのオフライン版（`~/.local/share/metis/cyberchef/`）は人が使う |
| requestbin、webhook.site | 外部の受信先は、参加者が規約を確認してから用意する |

## Crypto

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| SageMath | サンドボックスの `gp`（PARI/GP）、Python の `fpylll`（LLL/BKZ）、`gmpy2`、`sympy`。Sage 本体はホストの `DOT_SAGE=$TMPDIR/.sage sage -c '...'` |
| RsaCtfTool | サンドボックスの `RsaCtfTool --attack wiener,fermat,...`。factordb はネットワークが必要なので使えない |
| factordb、alpertron | 規約で外部への送信が許されているかを確かめてから、人が調べる |
| z3、pycryptodome | サンドボックスの Python |
| hashcat | ホストの GPU 版。Bash サンドボックスの中では動かないので、参加者の承認を得てから外で実行する |
| John the Ripper | サンドボックスの `john`（jumbo 版。`*2john` の補助ツールも入っている） |
| dCode、quipqiup | inline tools の `caesar`、`frequency`、`xor_single`、`rot13`。換字式暗号は Python で頻度分析をする |

## Rev

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| Ghidra、IDA、Binary Ninja | Ghidra MCP（`mcp__pyghidra-mcp__*`）と artifact tools の `disassemble`、`elf`、`pe` |
| radare2、objdump | artifact tools の `disassemble`、サンドボックスの `objdump` |
| upx | サンドボックスの `upx -d` |
| jadx、apktool、JD-GUI | サンドボックスの `jadx -d /work/out` |
| dnSpy、ILSpy | サンドボックスの `ilspycmd` |
| uncompyle6、pycdc、pyinstxtractor | サンドボックスの `pyinstxtractor`、`pycdc`、`pycdas` |
| gdb、ltrace、strace | `metis sandbox run --mode gdb|strace|ltrace`。拡張機能つきの gdb は `gef`、`pwndbg` |
| angr | 入っていない。z3 で制約を直接書く |

## Pwn

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| checksec | サンドボックスの `checksec --file=FILE`、artifact tools の `elf` |
| ROPgadget、ropper | サンドボックスの `ROPgadget --binary`、pwntools の `ROP` |
| one_gadget、seccomp-tools | サンドボックスの `one_gadget LIBC`、`seccomp-tools dump FILE` |
| pwndbg、GEF | サンドボックスの `pwndbg`、`gef`（gdb-multiarch） |
| pwntools | サンドボックスの Python。リモートへの送信は `metis remote pipe RUN IDX -- python3 solver.py` |
| libc database | 配布された libc を `--with` で渡す。外部のデータベースは人が調べる |

## OSINT と Misc

| カードに出てくる道具 | METIS で使うもの |
|---|---|
| Google Lens、Yandex 画像検索、ストリートビュー | 人が使う。会社のポリシーで、ローカルのファイルを外部へアップロードすることは禁止されているので、画像の検索は人が判断する |
| 公開のフライト情報（FlightRadar など） | 空港、日時、行き先を画像と投稿文から絞り込んでから、Daybreak が文字だけで時刻表を検索する（画像は上げない）。2026-11-28 のリハーサルでは、投稿時刻から最終便に近い 1 便に絞れた |
| Wayback Machine、crt.sh、whois | 許可されたドメインだけ `metis web request` で取る。Claude の allowedDomains に入っていなければ、人が調べる |
| 難解プログラミング言語の処理系 | サンドボックスの Python で処理系を書く |
