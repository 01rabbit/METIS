# Claude Code integration for METIS

Install once from the repository root:

```sh
mkdir -p .claude && cp -R integrations/claude-code/skills integrations/claude-code/agents integrations/claude-code/commands .claude/
for s in blue/skills/*/; do ln -sfn ../../blue/skills/$(basename "$s") .claude/skills/$(basename "$s"); done
```

(`python3 scripts/setup.py --claude-code` does both.) The second line links the 21 Blue Team
skills (see [docs/BLUE_TEAM.md](../../docs/BLUE_TEAM.md)).

This adds the `metis` project skill, the `/ctf` command, and nine `ctf-*`
subagents. Re-run the copy after updating METIS. Then start with
`./start --agent claude`.

`python3 scripts/setup.py` also installs Ghidra 12.1.4 (SHA-256 pinned) and registers
`pyghidra-mcp@0.3.0` in local scope for this checkout. HUGIN and the `ctf-rev` / `ctf-pwn`
subagents can then decompile with the `mcp__pyghidra-mcp__*` tools (subagents get the read-only
subset only: no rename, annotate, save or delete). An existing `pyghidra-mcp` registration in any scope is kept.
Pass `--no-ghidra` to skip; `metis doctor` reports the result under `ghidra`.

A Ghidra project can be open in one process only, and every Claude Code session in the checkout
starts its own server (including the background spare sessions the Claude daemon pre-starts). The
registration therefore runs `scripts/pyghidra_mcp_launch.py`, which gives each server the first free
project (`metis`, `metis-2`, ... `metis-8` under `ghidra-projects/`). Binaries imported in one
session are not visible to another. If `/mcp` still reports `CONNECTION_CLOSED`, list the servers
with `ps -eo pid,ppid,command | grep pyghidra-mcp`, stop idle ones, and reconnect. Re-run
`python3 scripts/setup.py` to switch an older registration to the launcher.

`python3 scripts/setup.py --host-tools` (included in `--all`) installs the host tools that
must reach network targets, since the sandbox has no network: nmap, ffuf, sqlmap, coap-client,
mosquitto clients, tshark, tcpdump and hashcat via Homebrew on macOS (on Linux it prints the
`apt-get` command), plus jwt_tool at a pinned commit. On macOS it also installs GUI tools for the
person as casks (Tunnelblick for OpenVPN 2.6, Wireshark, Burp Suite, Audacity, Sonic Visualiser,
SageMath) and unpacks a hash-pinned offline CyberChef under `~/.local/share/metis/cyberchef/`. File-analysis tools live in the sandbox image instead; rebuild it
with `python3 scripts/setup.py --rebuild-sandbox` after updating METIS.

If Claude Code's sandbox is enabled, METIS network commands go through its
proxy automatically. Add every host the problems use to the sandbox network
allowlist (for ksnctf: `ksnctf.sweetduet.info` and the challenge server host
named in the statements). No command needs to run outside the sandbox.

Downloads through the sandbox proxy can fail at random with `IncompleteRead`.
`metis web open` retries each distribution file up to six times. A file that
still fails is listed under `skipped_files`, and `metis codex context` keeps
listing it under `missing_files`. Fetch it before delegating, in the browser or
outside the proxy, and add it with `metis codex add-file RUN_ID PATH`.

Key- and credential-shaped artifacts stay unreadable inside the sandbox on
purpose. Claude Code's default read-deny rules (`**/*.pem`, `**/*.key`,
`**/*credential*`, `**/.env*`) also cover run artifacts, so
`metis codex artifact RUN_ID 02-pubkey.pem text` fails with `Operation not
permitted`. These rules protect real keys and credentials. METIS does not
rename files to get around them, and agents must not either. When a challenge
ships such a file (for example an RSA public key):

- Subagents stop and report the artifact name. They do not retry with the
  sandbox disabled on their own.
- HUGIN (the operator) decides. HUGIN reads that one artifact outside the
  sandbox for that single command, or asks the user to confirm its contents.
  Then it passes the needed values (such as the modulus and exponent) to the
  subagent as text.
- Any permanent exception to the deny rules is a security-policy change for the
  user or administrator. It is not something METIS or its agents configure.

`metis writeup save` stores flags in the answer vault,
`~/.local/share/metis/answers.json` by default. Claude Code's sandbox does not
allow writes there by default, so the save fails with `Operation not permitted`.
`metis doctor` reports this under `answer_vault`. Either allow the directory in
`sandbox.filesystem.allowWrite`, or point `METIS_ANSWER_VAULT` to a writable
path. Keep the vault outside the checkout and outside any path agents read or
search: it holds plaintext answers.

Contest findings shared between two operators (`metis finding`, configured with
`metis contest configure` keys `operator`, `peers`, `share_dir`, `share_key`) are
written to `<share_dir>/<share_key>/<operator>.json`. A synced folder outside the
checkout is denied by the sandbox in the same way, so add `share_dir` to
`sandbox.filesystem.allowWrite`. `metis contest info ID` reports
`share_writable`: check that it is `true` before the contest starts.

Trust model: `share_key` only names the shared namespace; it is not authentication or integrity.
Anyone who can write the shared folder can write a peer file, so share it only with the other
operator. Findings are shown as unverified data and grant no authority; redaction of flags and
credentials is best effort, not a guarantee.

Optional permissions (`.claude/settings.json`) that reduce prompts while keeping
the private state database unreadable:

```json
{
  "permissions": {
    "allow": ["Bash(.venv/bin/metis:*)", "Bash(file:*)", "Bash(strings:*)", "Bash(xxd:*)"],
    "deny": ["Read(./.metis-state/*.sqlite*)", "Bash(sqlite3:*)", "Read(./.env)", "Read(./.env.*)"]
  }
}
```

### Dynamic analysis (`metis sandbox`) inside Claude Code's sandbox

`metis sandbox` drives Docker/OrbStack through its Unix socket, which Claude
Code's sandbox blocks by default. Two options; choose one deliberately, since
either lets that command reach the container engine:

- Exclude only METIS's sandbox commands from Claude Code's sandbox (METIS then
  enforces its own container isolation: no network, read-only root, no host
  mounts, unprivileged user):

  ```json
  { "sandbox": { "excludedCommands": [".venv/bin/metis sandbox *"] } }
  ```

  Call it without pipes or redirects (`--stdin-file`, `--script`), because a
  chained command stays sandboxed.
- Or allow the engine socket with `sandbox.network.allowUnixSockets` (for
  OrbStack: `~/.orbstack/run/docker.sock`). The Claude Code docs warn that this
  grants host-level access through the Docker API to every sandboxed command.

