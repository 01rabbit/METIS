"""Issue #165: user-only prerequisites are detected statically and turned into questions."""
import io
import json
import sys
import tarfile

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_prerequisites import detect

BOT_JS = """import puppeteer from "puppeteer";
const FLAG = process.env.FLAG ?? "Alpaca{DUMMY}";
export const visit = async (url) => {
  const browser = await puppeteer.launch({ headless: "new" });
  const page = await browser.newPage();
  await page.setCookie({ name: "FLAG", value: FLAG, domain: "web", path: "/" });
  await page.goto(url, { timeout: 5000 });
};
"""
ELF_HEAD = b"\x7fELF\x02\x01\x01" + b"\x00" * 57 + b"/lib64/ld-linux-x86-64.so.2\x00" + b"\x00" * 64
DOCKERFILE = "FROM ubuntu:24.04@sha256:" + "c3" * 32 + "\nADD ./chal /chal\n"


def _tar(path, files):
    with tarfile.open(path, "w:gz") as archive:
        for name, data in files.items():
            data = data.encode() if isinstance(data, str) else data
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return path


def test_admin_bot_with_readable_flag_cookie_needs_external_receiver(tmp_path):
    archive = _tar(tmp_path / "uploader.tar.gz", {"app/bot/bot.js": BOT_JS, "app/web/app.py": "print('x')"})
    [finding] = detect([archive])
    assert finding["kind"] == "external_receiver"
    assert finding["evidence"] == ["app/bot/bot.js"]
    assert "external receiver" in finding["question"]


def test_http_only_cookie_is_not_flagged(tmp_path):
    archive = _tar(tmp_path / "b.tar.gz",
                   {"bot/bot.js": BOT_JS.replace('path: "/" }', 'path: "/", httpOnly: true }')})
    assert detect([archive]) == []


def test_binary_without_libc_and_pinned_image_needs_exact_libc(tmp_path):
    archive = _tar(tmp_path / "pwn.tar.gz", {"nwf/chal": ELF_HEAD, "nwf/Dockerfile": DOCKERFILE})
    [finding] = detect([archive])
    assert finding["kind"] == "exact_libc"
    assert finding["evidence"]["binaries"] == ["nwf/chal"]
    assert finding["evidence"]["base_images"][0].startswith("ubuntu:24.04@sha256:")
    assert "ret2gets" in finding["question"]


def test_shipped_libc_or_static_binary_is_not_flagged(tmp_path):
    shipped = _tar(tmp_path / "a.tar.gz",
                   {"p/chal": ELF_HEAD, "p/Dockerfile": DOCKERFILE, "p/libc.so.6": b"\x7fELF"})
    static = _tar(tmp_path / "s.tar.gz", {"p/chal": b"\x7fELF\x02" + b"\x00" * 200, "p/Dockerfile": DOCKERFILE})
    assert detect([shipped]) == [] and detect([static]) == []


def test_unreadable_or_plain_inputs_are_quiet(tmp_path):
    plain = tmp_path / "notes.txt"
    plain.write_text("nothing here")
    assert detect([plain, tmp_path / "missing.bin"]) == []


def test_cli_prerequisites_and_intake_report_findings(tmp_path, monkeypatch, capsys):
    archive = _tar(tmp_path / "uploader.tar.gz", {"bot/bot.js": BOT_JS})
    database = tmp_path / "state" / "metis.sqlite"
    base = ["metis", "codex", "--database", str(database)]
    monkeypatch.setattr(sys, "argv", [*base, "intake", "--title", "Uploader", "--description",
                                      "Report a URL to the admin bot", "--artifact", str(archive)])
    assert main() == 0
    intake = json.loads(capsys.readouterr().out)
    assert [item["kind"] for item in intake["user_prerequisites"]] == ["external_receiver"]
    monkeypatch.setattr(sys, "argv", [*base, "prerequisites", intake["run_id"]])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["user_prerequisites"][0]["kind"] == "external_receiver"
    assert CodexSession(database).user_prerequisites(intake["run_id"])[0]["evidence"] == ["bot/bot.js"]


def test_binary_with_its_own_shell_path_is_not_flagged(tmp_path):
    archive = _tar(tmp_path / "win.tar.gz", {"p/chal": ELF_HEAD + b"/bin/sh\x00", "p/Dockerfile": DOCKERFILE})
    assert detect([archive]) == []
