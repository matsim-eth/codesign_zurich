from __future__ import annotations

import subprocess

import pytest

from zrt import hosts
from zrt.data import PersonalSettings
from zrt.hosts import CommandResult, Host, HostError, LocalHost, SshHost

from fakes import FakeHost


# -- LocalHost ---------------------------------------------------------------------------------------

def test_local_run_and_failure():
    h = LocalHost()
    r = h.run("echo hello")
    assert r.returncode == 0 and r.stdout.strip() == "hello"
    with pytest.raises(HostError) as e:
        h.run("echo oops >&2; exit 3")
    assert "oops" in str(e.value) and "exit 3" in str(e.value)
    assert h.run("exit 2", check=False).returncode == 2


def test_local_files(tmp_path):
    h = LocalHost()
    p = (tmp_path / "a" / "b" / "f.txt").as_posix()
    h.write_text(p, "x\nyö\n")
    assert h.read_text(p) == "x\nyö\n"
    assert (tmp_path / "a" / "b" / "f.txt").read_bytes() == "x\nyö\n".encode("utf-8")
    assert h.exists(p) and not h.exists(p + ".no")
    h.mkdir((tmp_path / "m" / "n").as_posix())
    h.mkdir((tmp_path / "m" / "n").as_posix())
    assert (tmp_path / "m" / "n").is_dir()


def test_local_put_file_and_folder(tmp_path):
    h = LocalHost()
    src = tmp_path / "src"
    (src / "sub").mkdir(parents=True)
    (src / "sub" / "g.txt").write_text("g", encoding="utf-8")
    h.put(src / "sub" / "g.txt", (tmp_path / "out" / "g.txt").as_posix())
    assert (tmp_path / "out" / "g.txt").read_text(encoding="utf-8") == "g"
    h.put(src, (tmp_path / "copy").as_posix())
    assert (tmp_path / "copy" / "sub" / "g.txt").read_text(encoding="utf-8") == "g"


def test_local_expand():
    h = LocalHost()
    assert h.expand("/a/b") == "/a/b"
    assert h.expand("$HOME/x").endswith("/x") and "$" not in h.expand("$HOME/x")
    with pytest.raises(ValueError):
        h.expand("/a b; rm")


def test_hosts_follow_protocol():
    assert isinstance(LocalHost(), Host)
    assert isinstance(SshHost("u"), Host)
    assert isinstance(FakeHost(), Host)


# -- SshHost: command lines, with subprocess.run patched ---------------------------------------------

class Recorder:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.calls = []
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr

    def __call__(self, args, **kw):
        self.calls.append((args, kw))
        return subprocess.CompletedProcess(args, self.returncode, self.stdout, self.stderr)


@pytest.fixture
def rec(monkeypatch):
    r = Recorder()
    monkeypatch.setattr(hosts.subprocess, "run", r)
    return r


def test_ssh_run_command_line(rec):
    h = SshHost("u", ssh_auth_sock="/tmp/agent.sock", connect_timeout=7)
    h.run("echo 1", timeout=5)
    args, kw = rec.calls[0]
    assert args == ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=7", "u@euler.ethz.ch", "echo 1"]
    assert kw["env"]["SSH_AUTH_SOCK"] == "/tmp/agent.sock"
    assert kw["timeout"] == 5


def test_ssh_no_sock_keeps_environment(rec):
    SshHost("u").run("true")
    assert rec.calls[0][1]["env"] is None


def test_ssh_login_shell_quotes(rec):
    SshHost("u").run("module load x && echo 'a b'", login_shell=True)
    assert rec.calls[0][0][-1] == "bash -l -c 'module load x && echo '\"'\"'a b'\"'\"''"


def test_ssh_failure_raises_with_stderr(monkeypatch):
    monkeypatch.setattr(hosts.subprocess, "run", Recorder(returncode=255, stderr="Permission denied"))
    h = SshHost("u")
    with pytest.raises(HostError) as e:
        h.run("ls")
    assert "ls" in str(e.value) and "Permission denied" in str(e.value)
    assert h.run("ls", check=False).returncode == 255


def test_ssh_write_text(rec):
    SshHost("u").write_text("/home/u/a b/f.txt", "text")
    args, kw = rec.calls[0]
    assert args[-1] == "mkdir -p '/home/u/a b' && cat > '/home/u/a b/f.txt'"
    assert kw["input"] == b"text"


def test_ssh_write_text_sends_unix_bytes(rec):
    text = "#!/bin/bash\n#SBATCH --job-name=x\necho ö\n"
    SshHost("u").write_text("/home/u/job.sh", text)
    sent = rec.calls[0][1]["input"]
    assert isinstance(sent, bytes)
    assert sent == text.encode("utf-8")
    assert b"\r" not in sent
    assert rec.calls[0][1]["text"] is False


def test_ssh_read_exists_mkdir(monkeypatch):
    r = Recorder(stdout="content")
    monkeypatch.setattr(hosts.subprocess, "run", r)
    h = SshHost("u")
    assert h.read_text("/p/q r") == "content"
    assert r.calls[-1][0][-1] == "cat '/p/q r'"
    assert h.exists("/p") is True
    assert r.calls[-1][0][-1] == "test -e /p"
    r.returncode = 1
    assert h.exists("/p") is False
    r.returncode = 0
    h.mkdir("/p/new dir")
    assert r.calls[-1][0][-1] == "mkdir -p '/p/new dir'"


def test_ssh_expand(monkeypatch):
    r = Recorder(stdout="/cluster/home/u/x\n")
    monkeypatch.setattr(hosts.subprocess, "run", r)
    h = SshHost("u")
    assert h.expand("$HOME/x") == "/cluster/home/u/x"
    assert r.calls[0][0][-1] == "echo $HOME/x"
    with pytest.raises(ValueError):
        h.expand("$HOME/x; rm -rf /")
    assert len(r.calls) == 1


def test_ssh_put(rec, tmp_path):
    SshHost("u", hostname="h.example").put(tmp_path, "/r/dest dir")
    args, _ = rec.calls[0]
    assert args == ["scp", "-r", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", str(tmp_path),
                    "u@h.example:'/r/dest dir'"]


def test_ssh_from_settings():
    h = SshHost.from_settings(PersonalSettings(euler_user="abc", ssh_auth_sock="/s"))
    assert h.user == "abc" and h.ssh_auth_sock == "/s" and h.hostname == "euler.ethz.ch"
    with pytest.raises(ValueError, match="euler_user"):
        SshHost.from_settings(PersonalSettings())


def test_command_result_fields():
    r = CommandResult(0, "o", "e")
    assert (r.returncode, r.stdout, r.stderr) == (0, "o", "e")
