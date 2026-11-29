# 最後の砦 (pwn)

ある重要拠点の配電設備で、ディジタル保護リレー PR-2100 の調査が進められている。保護リレーは、事故を検知して遮断器に遮断を指令し、被害の波及を食い止める、系統保護の要——いわば「最後の砦」——となる機器である。しかし、前面パネルと保守ポートを受け持つ保守制御マイコンの資料は、十分に残されていない。

諸君は、設備運用チームから調査を命じられた技術担当者である。現地のシリアル-TCP 変換器を介して、この保守ポートにネットワークから接続できる。配布された保守制御マイコンのファームウェアを解析し、稼働中の機器を相手に、本来アクセスできないはずの保護された整定値を読み出して Flag を入手せよ。


配布ファイル：
* fw.bin — 保守制御マイコンのファーム(生イメージ)。逆アセンブラにはベース 0x0・ARM Cortex(Thumb)で読み込む。
* PR-2100_保守マイコン_データシート抜粋.md — コア・メモリマップ・周辺の抜粋。
* lcd_viewer.html — 前面パネル(液晶)の表示データ(1024バイト)を貼り付けると画面に描画するビューア。
* README.md — 配布物の説明と、手元での動かし方(Docker または qemu、Windows での接続方法を含む)。
* Dockerfile / docker-compose.yml / run_instance.sh — 手元で動かす練習用インスタンス(任意。qemu 単体でも可)。


接続先: **nc pwn-03.ctfd.contest 30004**

※VPN接続した状態で接続ください。

※ 操作してよいのは、コンテスト基盤が案内する接続先(問題環境)のみとする。


解答形式: FLAG{XXXXXXXX}(半角英数記号)

Contest standard flag format: FLAG{XXXXXXXX}
Files (in files/): 00-problem.json, .metis-added/docker-compose.yml, .metis-added/Dockerfile, .metis-added/fw.bin, .metis-added/lcd_viewer.html, .metis-added/PR-2100__.md, .metis-added/README.md, .metis-added/run_instance.sh, .metis-remote/d42074fc380744639f076e88bbde64d0.recv, .metis-remote/dc45a8bc6ce842c9b6aa06a6bae30053.recv, .metis-remote/c5c53a841d30432b8e8a24ebc288bd31.recv, .metis-remote/f977cfc127194549b19cc6c49d72d323.recv, .metis-remote/1cf01bf34da1402cbba8c51e885f4faf.recv, .metis-remote/556f9bf5132942c1b1b464b19c7702d6.recv, .metis-remote/e3000a98783047dd892c1eb5bb0fdb17.json, .metis-remote/a9bd076cefcb45f492ca29f2ee8c021a.recv, .metis-remote/349615ea29604dd7970a23177085c021.recv

## Daybreak findings (verified)
- Disassembly: ./.metis-state/work/c18/fw.asm (capstone, base 0, Thumb, Cortex-M).
- Console commands: help, meter, info, screen, diag <n> <hex>, login [resp8hex], status, setcfg <hex>, setting <idx2hex>.
- login: response = printed challenge XOR 0x5a6b7c8d (literal 0x12a8) -> level 1 (verified live).
- setting idx >= 0x20 is served by the SVC handler at 0x1f4 only when level > 2; protected store at 0x20080000.
- diag clamps n to 0x80 but the local buffer is 0x40 bytes (prints adjacent stack bytes, e.g. canary). setcfg copies up to 0x100 bytes into a 0x20-byte buffer and needs level != 0.
- Task: determine statically, and with a local qemu run of fw.bin if useful, how the level can reach > 2 (or how the protected store / LCD screen buffer can expose the protected setting), and output the exact console command sequence for the operator to send to the live service. Do not interact with the network yourself.
