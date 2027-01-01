# Before you start: requirements for phase 1

Status: adopted on 13 Dec 2026.

Work through this list once, before your first task. Each step ends with a check; the step is done when the check
passes. When every check passes, tell Lorenzo. If a step needs an invitation, a token or a decision, ask Lorenzo.

How we work together is in `phase_1/collaboration_protocol.md`; the study itself is in `phase_1/scoping.tex` and
`phase_1/spec.tex`.

## 1. Accounts

| Account | How you get it | Check |
|---|---|---|
| Jira, project `ZRT` (https://ethz-team-osn2vcp9.atlassian.net) | Lorenzo invites you; accept the invitation in the e-mail from Atlassian | you see the project's board (https://ethz-team-osn2vcp9.atlassian.net/jira/software/projects/ZRT/boards/2) and the tasks assigned to you |
| GitHub, repository `matsim-eth/codesign_zurich` | Lorenzo gives you write access; accept the invitation in the e-mail from GitHub | you have accepted GitHub's invitation to the repository |
| GitLab, private group `zurich-robotaxi` (https://gitlab.nccr-automation.ch) | Lorenzo adds you, once CSFM has authorised you to hold the model (protocol, section 5) | you see the projects `model` and `results` at https://gitlab.nccr-automation.ch/zurich-robotaxi |
| Euler, ETH's computing cluster | your first SSH login creates it (section 4); outside ETH, you first need an ETH guest account, which your ETH sponsor asks the department's IT support group to create, with the VPN enabled | you can log in |

## 2. Software on your computer

On Windows, run the commands of this file in Git Bash, which comes with Git for Windows.

| Software | How to get it | Check |
|---|---|---|
| Git with Git LFS, the extension for large files | Windows: Git for Windows (https://git-scm.com/downloads), which includes Git LFS. macOS: `brew install git git-lfs`. Debian or Ubuntu: `sudo apt install git git-lfs` | `git lfs version` prints a version |
| JDK 25 (the continuous integration uses Azul Zulu 25) | the installer of Azul Zulu 25 for your system, from https://www.azul.com/downloads/?version=java-25-lts&package=jdk | `java -version` prints version 25 |
| Maven | macOS: `brew install maven`. Debian or Ubuntu: `sudo apt install maven`. Windows: the binary zip archive from https://maven.apache.org/download.cgi, unpacked, with its folder `bin` on the `PATH` (below) | `mvn -v` prints a version and Java 25 |
| LaTeX with `latexmk`, to rebuild the PDFs in `phase_1` | TeX Live (https://tug.org/texlive/), which includes `latexmk`, or MiKTeX (https://miktex.org/download) | `latexmk -v` prints a version |
| PlantUML and Graphviz, only to change the diagrams `phase_1/*.puml` | PlantUML: the file `plantuml-<version>.jar` of the latest release, from https://github.com/plantuml/plantuml/releases; it runs on the JDK above. Graphviz, which draws the layout: macOS `brew install graphviz`; Debian or Ubuntu `sudo apt install graphviz`; Windows the ZIP archive from https://graphviz.org/download/, unpacked in a folder of your choice. Then set the environment variable `GRAPHVIZ_DOT` to the program `dot` (on Windows `<folder>\bin\dot.exe`) | `java -jar <path of the jar> -testdot` prints the Graphviz version and `Installation seems OK` |
| Docker, only to run the experiments of the report or to check the container (`phase_1/pipeline/README.md`, section 3.6) | Windows and macOS: Docker Desktop, from https://www.docker.com/products/docker-desktop/. Debian or Ubuntu: Docker Engine, as https://docs.docker.com/engine/install/ says | with Docker started, `docker version` prints a part `Client` and a part `Server` |
| Python 3.10, 3.11, 3.12 or 3.13, for the study's package `phase_1/pipeline`; the fixed versions of its libraries have no ready package for a later Python | https://www.python.org/downloads/. macOS: `brew install python@3.13`, whose command is `python3.13`. Debian or Ubuntu: `sudo apt install python3 python3-venv` | `python --version` (macOS or Linux: `python3 --version` or, for example, `python3.13 --version`) prints one of the four versions. Use this command also to make the environment of the package (`phase_1/pipeline/README.md`, section 1.1) |

If `java -version` or `mvn -v` shows another Java, or `mvn` is not found, set the variables of your shell. Add these
two lines, with your own folders, to `~/.bashrc` (on macOS, to `~/.zshrc`), then open a new terminal:

```text
export JAVA_HOME="<folder of JDK 25>"
export PATH="$JAVA_HOME/bin:<folder of Maven>/bin:$PATH"
```

Then get the code and run the test of the robotaxi setup:

```text
git clone --branch cmdp_codesign https://github.com/matsim-eth/codesign_zurich.git
cd codesign_zurich
mvn -pl switzerland -am test -Dtest=TestSwissDrtSetup -Dsurefire.failIfNoSpecifiedTests=false -Dmatsim.preferLocalDtds=true
```

Check: Maven ends with `BUILD SUCCESS`, and `TestSwissDrtSetup` passes.

The study's own code is the Python package `phase_1/pipeline`: the run builder, the run executor, the metric
extraction and the search (with BoTorch). Its README gives the commands that set up its environment, and a check.

In the folder `codesign_zurich`, make your copy of the personal settings. Later steps fill it in; git ignores it:

```text
cp phase_1/settings.template.yaml phase_1/settings.local.yaml
```

## 3. The model (confidential)

The scenario data and the calibrated model are confidential under a data agreement with the Centre for Sustainable
Future Mobility (CSFM) of ETH Zurich. Read the rules in the protocol, section 5, before you copy any file.

You may keep a working copy on your own work computer. You clone it over SSH, so GitLab must know the SSH key of your
computer. If you have no key yet, create one with the first command below, and choose a passphrase. The second
command prints the public part of the key:

```text
ssh-keygen -t ed25519
cat ~/.ssh/id_ed25519.pub
```

Open https://gitlab.nccr-automation.ch/-/user_settings/ssh_keys, click *Add new key*, paste the printed line into
the field *Key*, and click *Add key*. Check: `ssh -T git@gitlab.nccr-automation.ch` prints
`Welcome to GitLab, @<your GitLab user name>!`.

Then clone the model next to the folder `codesign_zurich`, never inside it: a copy inside it could enter the public
repository by mistake. From the folder `codesign_zurich`:

```text
cd ..
git lfs install
git clone --branch model-v2 git@gitlab.nccr-automation.ch:zurich-robotaxi/model.git
```

Check: `ls -l model/scenario/zurich_population.xml.gz` shows about 224 MB. A file of about 130 bytes is a Git LFS
pointer: the download did not happen. Then run `git -C model lfs pull`, and check again.

In the same folder, clone the results store, which holds the results of the report's experiments:

```text
git clone git@gitlab.nccr-automation.ch:zurich-robotaxi/results.git
```

Check: `ls results` lists `README.md`. Write the location of this clone into `results_store_dir` of your personal
settings (`codesign_zurich/phase_1/settings.local.yaml`).

## 4. Euler: access and the model

Log in from the ETH network or through the ETH VPN, with your ETH user name and password:

```text
ssh <ETH user name>@euler.ethz.ch
```

Check 1, the connection: on Euler, `my_share_info` lists the shares you may use, and `lquota` lists your storage.
The pilots run on the public share (protocol, section 6): write `public` into `euler_share` of your personal
settings.

### Access for a coding agent

A coding agent, such as Claude Code, cannot type a password. It reaches Euler through an SSH agent: a program on
your computer that holds your unlocked key in memory. You type the password and the passphrase yourself; the
coding agent never sees them, nor your private key. On Windows, run these commands in Git Bash, not in
PowerShell: PowerShell has no `ssh-copy-id`, and its `ssh-agent` is a Windows service that is often disabled.

Once: if you have no SSH key yet, create one with a passphrase; then authorise it on Euler (it asks for your ETH
password):

```text
ssh-keygen -t ed25519
ssh-copy-id -i ~/.ssh/id_ed25519.pub <ETH user name>@euler.ethz.ch
```

At the start of each working session: start an SSH agent on a fixed socket, and load your key (it asks for the
passphrase):

```text
ssh-agent -a ~/.ssh/euler-agent.sock
SSH_AUTH_SOCK=~/.ssh/euler-agent.sock ssh-add ~/.ssh/id_ed25519
```

The coding agent then runs each command on Euler in this form:

```text
SSH_AUTH_SOCK=~/.ssh/euler-agent.sock ssh -o BatchMode=yes <ETH user name>@euler.ethz.ch '<command>'
```

Check: with `hostname` as the command, it prints the name of a login node and asks for nothing.

- Write your ETH user name and the socket path into your personal settings, `phase_1/settings.local.yaml`, under
  the keys `euler_user` and `ssh_auth_sock`. Tell your coding agent to read them there; Claude Code finds them
  through `CLAUDE.md`.
- A command that needs `module load` runs in a login shell: `'bash -l -c "<command>"'` in place of `'<command>'`.
- Keep the socket path short: a long path is refused.
- After you log out of your computer, the agent stops, but its socket file stays. Then `ssh-agent -a` answers
  `Address already in use`, and `SSH_AUTH_SOCK=~/.ssh/euler-agent.sock ssh-add -l` answers `Connection refused`.
  Remove the old file with `rm ~/.ssh/euler-agent.sock`, then start the agent again. If `ssh-add -l` lists your key
  instead, the old agent still runs: keep using it.
- Stop the agent at the end: `SSH_AUTH_SOCK=~/.ssh/euler-agent.sock ssh-agent -k`.

### The model and the jar on Euler

Clone the model into the folder `nobackup` of your Euler home, with the read-only deploy token that Lorenzo gives
you: a token user name and a token, with an expiry date. Euler makes no backup of a folder with this name, so deleting
your clone at the end of the project deletes the model there (Lorenzo, 30 Dec 2026). Never store a personal private key on Euler. Keep the token only on Euler: type these
commands yourself, in your own SSH session on Euler, not through a coding agent. The two `read` commands ask for the
token user name and the token; the token is not shown, and it does not enter the shell history.

```text
module load stack/2025-06 gcc/12.2.0
module load git-lfs/3.5.1
git lfs install
read -r -p "Token user name: " TOKEN_USER
read -r -s -p "Token: " TOKEN; echo
mkdir -p $HOME/nobackup
git clone --branch model-v2 "https://$TOKEN_USER:$TOKEN@gitlab.nccr-automation.ch/zurich-robotaxi/model.git" $HOME/nobackup/model
unset TOKEN
```

Check: `ls -l $HOME/nobackup/model/scenario/zurich_population.xml.gz` shows about 224 MB. If it shows about 130
bytes, Git LFS did not download the large files: run `git -C $HOME/nobackup/model lfs pull`, and check again. If it
stays small, tell Lorenzo.

On your work computer, write two locations on Euler into your personal settings:

- `scenario_dir`: the scenario, `/cluster/home/<ETH user name>/nobackup/model/scenario`;
- `runs_root`: the root folder of your runs, for example `/cluster/scratch/<ETH user name>/zrt_runs`. A run writes
  about 2.9 GiB there. Euler's rule is that files on Scratch are deleted after two weeks, so keep nothing there that
  must last. Do not count on this deletion either: a file that somebody reads again stays longer.

If your clone is in `$HOME/model`, move it when none of your runs waits or runs, because a run reads the scenario there.
Type these commands in your SSH session on Euler, not in a terminal of your work computer:

```text
mkdir -p $HOME/nobackup
mv $HOME/model $HOME/nobackup/model
```

Check: `git -C $HOME/nobackup/model describe --tags` prints `model-v2`. Then change `scenario_dir` as above.

- The clone keeps the token in the file `$HOME/nobackup/model/.git/config`. Your Euler home is private: only you can read it.
- Every later Git command in this clone that changes its files, such as `git checkout` or `git pull`, needs Git LFS:
  run the two `module load` commands above first, in each new login. Change the clone only when none of your runs waits
  or runs, and after your experiment has ended: an experiment stops when the clone is at another tag.
- When the token expires, Git answers `Authentication failed`. Ask Lorenzo for a new token, and put it into the
  clone:

```text
read -r -p "Token user name: " TOKEN_USER
read -r -s -p "Token: " TOKEN; echo
git -C $HOME/nobackup/model remote set-url origin "https://$TOKEN_USER:$TOKEN@gitlab.nccr-automation.ch/zurich-robotaxi/model.git"
unset TOKEN
```

Build the jar on Euler (`phase_1/spec.tex`, *Using Euler*, rule *Build on Euler*). The build takes about 5 minutes
on a login node.

```text
module load stack/2024-06 gcc/12.2.0
module load openjdk/25.0.2_10
module load maven/3.8.4
git clone --depth 1 --branch cmdp_codesign https://github.com/matsim-eth/codesign_zurich.git $HOME/codesign_zurich
cd $HOME/codesign_zurich
mvn -B -Pstandalone -pl switzerland -am clean package -DskipTests -Drust.router.bundle.skip=true
```

Check: Maven ends with `BUILD SUCCESS`, and `ls -l switzerland/target/switzerland.jar` shows about 135 MB.

To update the jar later, check first that none of your runs waits or runs (`squeue -u $USER`), because the runs use
this clone and its jar. Then, in a session with the three `module load` lines above:

```text
cd $HOME/codesign_zurich
git pull --ff-only
mvn -B -Pstandalone -pl switzerland -am clean package -DskipTests -Drust.router.bundle.skip=true
git rev-parse --short HEAD
```

Keep the word `clean`. Without it, a build over an older jar gave a jar with the old classes, and Maven reported no
error (seen on 31 Dec 2026). The last command prints the commit: it is the `code_version` of the run files that use
this jar.

### Containers on Euler

Only for the experiments of the report that you run on Euler itself. Euler gives the right to run containers on
request. In your SSH session on Euler:

```text
get-access apptainer
```

Answer its question with `y`. The access can take up to 90 minutes. Check, in a new SSH session:
`id | grep ID-HPC-SINGULARITY` prints a line. The rest is in `phase_1/pipeline/README.md`, section 3.6.

## 5. Check 2: a short run of the baseline

A run of 2 iterations of the supplied config, on the public share. It took 9.5 minutes on 48 cores and 16.5 GiB
of memory (13 Dec 2026), plus the wait in the queue. The job script goes into a folder of your Scratch,
`$SCRATCH/zrt_test/run_test.sbatch`. Paste this block whole into your session on Euler: it creates the folder and
writes the script.

```bash
mkdir -p $SCRATCH/zrt_test
cat > $SCRATCH/zrt_test/run_test.sbatch <<'EOF'
#!/bin/bash
#SBATCH --job-name=zrt-baseline-test
#SBATCH --account=public
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=48
#SBATCH --mem-per-cpu=2560M
#SBATCH --time=01:00:00
#SBATCH --output=%x_%j.out
#SBATCH --error=%x_%j.err

set -euo pipefail
module load stack/2024-06 gcc/12.2.0
module load openjdk/25.0.2_10

RUN=$SCRATCH/zrt_test
mkdir -p $RUN/work
cd $RUN/work
java -Djava.awt.headless=true -Xmx100g -jar $HOME/codesign_zurich/switzerland/target/switzerland.jar \
  --config-path $HOME/nobackup/model/scenario/zurich_config.xml \
  --config:controller.outputDirectory $RUN/output \
  --config:controller.lastIteration 1 \
  --config:eqasim:networkCalibration.calibrate agent,subpopulations
EOF
```

Submit it from that folder:

```text
cd $SCRATCH/zrt_test
sbatch run_test.sbatch
```

`sbatch` prints `Submitted batch job <job id>`. Follow the job with `squeue -u $USER`.

Check 2, the baseline works: `sacct -j <job id>` shows the state `COMPLETED`, and
`cut -d';' -f1 $SCRATCH/zrt_test/output/modestats.csv` prints `iteration`, `0` and `1`, one per line.

The output contains the synthetic population, so it falls under the data agreement: only authorised people may
hold it, and it is deleted at the end of the project (protocol, section 5). Do not wait for Scratch to delete it. When
both checks have passed, delete the folder yourself, in your SSH session on Euler: `rm -r $SCRATCH/zrt_test`. Check:
`ls $SCRATCH` does not show `zrt_test`.

## 6. Read before your first task

- `phase_1/collaboration_protocol.md`: Jira, branches and pull requests, interface changes, the model, Euler.
- `phase_1/spec.tex`: the section *Roles*, and the sections of the components and interfaces that you own.
- `CLAUDE.md`, if you work with Claude Code.

## If a step fails

| Symptom | What to do |
|---|---|
| On Windows, Maven cannot download its dependencies, or Git LFS reports `certificate signed by unknown authority` | Use the Windows certificate store. For Maven, run `export MAVEN_OPTS=-Djavax.net.ssl.trustStoreType=Windows-ROOT` (add the line to `~/.bashrc` to keep it), then run Maven again with the option `-U`, which retries the failed downloads. For the model, clone with `git -c http.sslBackend=schannel clone ...`, then run `git config http.sslBackend schannel` in the clone |
| On Euler, `java` or `mvn` is not found after `module load` | Load the modules in separate commands, as above, and never pipe a `module load` command: the pipe loses the loaded modules |
| The Euler job waits long in the queue | The public share has at most 48 cores per user; `squeue -j <job id>` gives the reason |
| Anything else | Ask Lorenzo, or comment in your Jira task |
