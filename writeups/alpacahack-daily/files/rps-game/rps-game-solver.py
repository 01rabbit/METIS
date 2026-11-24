# RPS GAME solver (stdin/stdout). Each round the opponent is hands[0] after a stable
# sort keyed by random bits. Track a Bayesian belief over the 6 hand orders and play
# the move that beats the most likely next opponent move. Need 600 wins in 1000 rounds.
# Usage: python3 -I rps-game.py < /dev/tty-or-pipe   (flag line is echoed to stderr)
import itertools
import re
import sys

HANDS = ["r", "p", "s"]
MOVE_RE = re.compile(r"Opponent: ([rps]), You: ([rps])")
FLAG_RE = re.compile(r"Flag: (\S+)")


def successors(state):
    out = []
    for bits in itertools.product([0, 1], repeat=3):
        keys = dict(zip(state, bits))
        out.append(tuple(sorted(state, key=lambda x: keys[x])))
    return out  # 8 equally likely successors


class Tracker:
    def __init__(self):
        self.belief = {tuple(HANDS): 1.0}
        self.nb = {}

    def next_guess(self):
        nb = {}
        for p, w in self.belief.items():
            for s in successors(p):
                nb[s] = nb.get(s, 0.0) + w / 8.0
        self.nb = nb
        dist = {h: 0.0 for h in HANDS}
        for s, w in nb.items():
            dist[s[0]] += w
        return max(dist, key=dist.get)

    def observe(self, opp):
        kept = {p: w for p, w in self.nb.items() if p[0] == opp}
        z = sum(kept.values())
        self.belief = {p: w / z for p, w in kept.items()}


def main():
    inp = sys.stdin.buffer
    out = sys.stdout.buffer
    tr = Tracker()
    transcript = []  # everything the server sent, for flag search

    def read_until_prompt():
        # the server prints "Round k > " without a newline; read until it ends with "> "
        buf = b""
        while not buf.endswith(b"> "):
            c = inp.read(1)
            if not c:
                break
            buf += c
        transcript.append(buf)
        return buf.endswith(b"> ")

    got_prompt = read_until_prompt()
    while got_prompt:
        guess = tr.next_guess()
        you = HANDS[(HANDS.index(guess) + 1) % 3]  # beats the predicted opponent move
        out.write((you + "\n").encode())
        out.flush()
        # read the result lines of this round (end at "Win count:" line)
        opp = None
        while True:
            line = inp.readline()
            if not line:
                break
            transcript.append(line)
            s = line.decode(errors="replace")
            mm = MOVE_RE.search(s)
            if mm:
                opp = mm.group(1)
            if s.startswith("Win count:"):
                break
        if opp is None:
            break  # game over or unexpected output
        tr.observe(opp)
        got_prompt = read_until_prompt()

    # drain the tail (final flag line, if any) and look for it
    transcript.append(inp.read())
    text = b"".join(transcript).decode(errors="replace")
    m = FLAG_RE.search(text)
    if m:
        sys.stderr.write(m.group(0) + "\n")
    else:
        sys.stderr.write("no flag line seen (Leave the game or wrong play)\n")
    sys.stderr.flush()


if __name__ == "__main__":
    main()
