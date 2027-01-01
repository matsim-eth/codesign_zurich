from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from zrt import hosts
from zrt.data import PersonalSettings
from zrt.hosts import CommandResult, ConnectionLost, Host, HostError, LocalHost, SshHost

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


@pytest.mark.parametrize("value", [None, ""])
def test_local_expand_stops_on_a_variable_that_is_not_set_or_empty(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("ZRT_TEST_FOLDER", raising=False)
    else:
        monkeypatch.setenv("ZRT_TEST_FOLDER", value)
    with pytest.raises(HostError, match=r"variable ZRT_TEST_FOLDER of the path '\$ZRT_TEST_FOLDER/zrt_runs'"):
        LocalHost().expand("$ZRT_TEST_FOLDER/zrt_runs")


def test_expand_refuses_a_dollar_without_a_name():
    with pytest.raises(HostError, match="starts no variable name"):
        LocalHost().expand("/a/$/b")


def test_ssh_expand_names_the_variable_that_is_not_set(monkeypatch):
    error = Recorder(returncode=127, stderr=b"bash: line 1: SCRATCH: zrt_unset\n")
    monkeypatch.setattr(hosts.subprocess, "run", error)
    with pytest.raises(HostError, match=r"variable SCRATCH of the path '\$SCRATCH/zrt_runs'"):
        SshHost("u").expand("$SCRATCH/zrt_runs")


def test_local_expand_sends_no_second_bash(monkeypatch):
    host, commands = LocalHost(), []
    run = host.run

    def record(command, **kw):
        commands.append(command)
        return run(command, **kw)

    monkeypatch.setattr(host, "run", record)
    host.expand("$HOME/x")
    assert commands == ["echo ${HOME:?zrt_unset}/x"]


def test_the_command_of_ssh_expand_works_in_a_real_bash(monkeypatch):
    with monkeypatch.context() as patch:
        sent = Recorder(stdout="/x\n")
        patch.setattr(hosts.subprocess, "run", sent)
        SshHost("u").expand("$ZRT_TEST_FOLDER/zrt_runs")
    command = sent.calls[0][0][-1]
    monkeypatch.setenv("ZRT_TEST_FOLDER", "folder")
    assert LocalHost().run(command).stdout.strip() == "folder/zrt_runs"
    monkeypatch.delenv("ZRT_TEST_FOLDER")
    result = LocalHost().run(command, check=False)
    assert result.returncode == 127 and "ZRT_TEST_FOLDER: zrt_unset" in result.stderr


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


# with these options, a connection that goes silent in the middle of a call ends with 255
ALIVE = ["-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=3"]


def test_ssh_run_command_line(rec):
    h = SshHost("u", ssh_auth_sock="/tmp/agent.sock", connect_timeout=7)
    h.run("echo 1", timeout=5)
    args, kw = rec.calls[0]
    assert args == ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=7", *ALIVE, "u@euler.ethz.ch", "echo 1"]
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


def test_ssh_exit_status_255_raises_also_without_check(monkeypatch):
    r = Recorder(returncode=255, stderr="Connection closed by remote host.")
    monkeypatch.setattr(hosts.subprocess, "run", r)
    with pytest.raises(HostError, match="Connection closed by remote host"):
        SshHost("u").run("ls", check=False)
    r.returncode = 2
    assert SshHost("u").run("ls", check=False).returncode == 2


def test_ssh_exit_status_255_is_a_lost_connection_in_run_put_and_get(monkeypatch, tmp_path):
    monkeypatch.setattr(hosts.subprocess, "run", Recorder(returncode=255, stderr="Connection timed out"))
    h = SshHost("u")
    for call in (lambda: h.run("ls"), lambda: h.run("ls", check=False), lambda: h.put(tmp_path, "/r/x"),
                 lambda: h.get("/r/x", tmp_path / "x")):
        with pytest.raises(ConnectionLost, match="Connection timed out"):
            call()


def test_another_exit_status_of_scp_is_not_a_lost_connection(monkeypatch, tmp_path):
    monkeypatch.setattr(hosts.subprocess, "run", Recorder(returncode=1, stderr="No such file"))
    h = SshHost("u")
    for call in (lambda: h.put(tmp_path, "/r/x"), lambda: h.get("/r/x", tmp_path / "x")):
        with pytest.raises(HostError, match="No such file") as e:
            call()
        assert not isinstance(e.value, ConnectionLost)


def test_ssh_time_out_names_the_command_and_not_the_account(monkeypatch):
    def slow(args, **kw):
        raise subprocess.TimeoutExpired(args, 5)

    monkeypatch.setattr(hosts.subprocess, "run", slow)
    with pytest.raises(subprocess.TimeoutExpired) as e:
        SshHost("u").run("sbatch x", timeout=5)
    assert e.value.cmd == "sbatch x" and e.value.timeout == 5
    assert "sbatch x" in str(e.value) and "u@euler.ethz.ch" not in str(e.value)
    assert e.value.__suppress_context__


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
    assert r.calls[0][0][-1] == "bash -c 'echo ${HOME:?zrt_unset}/x'"
    with pytest.raises(ValueError):
        h.expand("$HOME/x; rm -rf /")
    assert len(r.calls) == 1


def test_ssh_put(rec, tmp_path):
    SshHost("u", hostname="h.example").put(tmp_path, "/r/dest")
    args, _ = rec.calls[0]
    assert args == ["scp", "-r", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", *ALIVE, str(tmp_path),
                    "u@h.example:/r/dest"]  # no shell quoting: scp uses SFTP


@pytest.mark.parametrize("remote", ["/r/dest dir", "/r/'x'", "/r/a;b", "/r/$HOME", "/r/../x", "/r/a\nb", ""])
def test_ssh_put_and_get_refuse_unsafe_remote_paths(rec, tmp_path, remote):
    h = SshHost("u")
    with pytest.raises(ValueError, match="remote path"):
        h.put(tmp_path, remote)
    with pytest.raises(ValueError, match="remote path"):
        h.get(remote, tmp_path / "x")
    assert rec.calls == []


@pytest.mark.parametrize("user", ["-oProxyCommand=x", "", "A", "a b", "a@b", "a\nb", "a;b"])
def test_ssh_user_is_validated(user):
    with pytest.raises(ValueError, match="ssh user"):
        SshHost(user)


def test_ssh_user_accepts_normal_names():
    assert SshHost("ab_c.d-1").user == "ab_c.d-1"


def test_ssh_exists_raises_when_ssh_itself_fails(monkeypatch):
    r = Recorder(returncode=255, stderr="Connection timed out")
    monkeypatch.setattr(hosts.subprocess, "run", r)
    with pytest.raises(HostError, match="Connection timed out"):
        SshHost("u").exists("/p")
    r.returncode = 1
    assert SshHost("u").exists("/p") is False


def test_ssh_get_with_a_windows_path_uses_cwd_and_a_relative_target(monkeypatch, tmp_path):
    """scp reads 'C:' as a host name: run in the parent folder with a relative target, rename at the end."""
    calls = []

    def fake_run(args, **kw):
        calls.append((args, kw))
        target = Path(kw["cwd"]) / args[-1]  # scp creates the copy
        (target / "sub").mkdir(parents=True)
        (target / "sub" / "f.txt").write_text("data")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(hosts.subprocess, "run", fake_run)
    local = tmp_path / "cache" / "run1"
    SshHost("u", hostname="h.example").get("/r/e/run1/outputs", local)
    args, kw = calls[0]
    assert args[:-2] == ["scp", "-r", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", *ALIVE]
    assert args[-2] == "u@h.example:/r/e/run1/outputs"
    assert kw["cwd"] == str(local.parent)
    assert args[-1] == Path(args[-1]).name and ":" not in args[-1] and args[-1].startswith("run1.part-")
    assert (local / "sub" / "f.txt").read_text() == "data"
    assert [p.name for p in local.parent.iterdir()] == ["run1"]  # the temporary name is gone


def test_ssh_get_failure_leaves_no_complete_looking_folder(monkeypatch, tmp_path):
    monkeypatch.setattr(hosts.subprocess, "run", Recorder(returncode=1, stderr="lost connection"))
    local = tmp_path / "cache" / "run1"
    with pytest.raises(HostError, match="lost connection"):
        SshHost("u").get("/r/x", local)
    assert not local.exists()


def test_local_get_copies_through_a_temporary_name(tmp_path):
    src = tmp_path / "src"
    (src / "d").mkdir(parents=True)
    (src / "d" / "a.txt").write_text("a")
    LocalHost().get(src.as_posix(), tmp_path / "out" / "copy")
    assert (tmp_path / "out" / "copy" / "d" / "a.txt").read_text() == "a"
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["copy"]
    LocalHost().get((src / "d" / "a.txt").as_posix(), tmp_path / "out" / "one.txt")
    assert (tmp_path / "out" / "one.txt").read_text() == "a"


def test_fake_host_get(tmp_path):
    fake = FakeHost()
    fake.files["/r/e/o/ITERS/it.1/x.csv"] = "x"
    fake.get("/r/e/o", tmp_path / "got")
    assert (tmp_path / "got" / "ITERS" / "it.1" / "x.csv").read_text() == "x"


def test_ssh_from_settings():
    h = SshHost.from_settings(PersonalSettings(euler_user="abc", ssh_auth_sock="/s"))
    assert h.user == "abc" and h.ssh_auth_sock == "/s" and h.hostname == "euler.ethz.ch"
    with pytest.raises(ValueError, match="euler_user"):
        SshHost.from_settings(PersonalSettings())


def test_command_result_fields():
    r = CommandResult(0, "o", "e")
    assert (r.returncode, r.stdout, r.stderr) == (0, "o", "e")


def test_two_copies_get_their_own_temporary_name(tmp_path):
    """The process number is the same in every container, so it cannot tell two copies apart."""
    names = {hosts._unique_sibling(tmp_path / "run1").name for _ in range(20)}
    assert len(names) == 20 and all(n.startswith("run1.part-") for n in names)
