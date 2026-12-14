# Before you start: requirements for phase 1

Status: adopted on 13 Dec 2026.

Work through this list once, before your first task. Each step ends with a check; the step is done when the check
passes. When every check passes, tell Lorenzo. If a step needs an invitation, a token or a decision, ask Lorenzo.

How we work together is in `phase_1/collaboration_protocol.md`; the study itself is in `phase_1/scoping.tex` and
`phase_1/spec.tex`.

## 1. Accounts

| Account | How you get it | Check |
|---|---|---|
| Jira, project `ZRT` (https://ethz-team-osn2vcp9.atlassian.net) | Lorenzo invites you | you see the project's board and the tasks assigned to you |
| GitHub, repository `matsim-eth/codesign_zurich` | Lorenzo gives you write access | you have accepted GitHub's invitation to the repository |
| GitLab, private group `zurich-robotaxi` (https://gitlab.nccr-automation.ch) | Lorenzo adds you, once CSFM has authorised you to hold the model (protocol, section 5) | you see the project `model` |
| Euler, ETH's computing cluster | your first SSH login creates it (section 4); outside ETH, you first need an ETH guest account, which your ETH sponsor asks the department's IT support group to create, with the VPN enabled | you can log in |

## 2. Software on your computer

| Software | Check |
|---|---|
| Git with Git LFS, the extension for large files | `git lfs version` prints a version |
| JDK 25 (the continuous integration uses Azul Zulu 25) | `java -version` prints version 25 |
| Maven | `mvn -v` prints a version and Java 25 |

Then get the code and run the test of the robotaxi setup:

```text
git clone --branch cmdp_codesign https://github.com/matsim-eth/codesign_zurich.git
cd codesign_zurich
mvn -pl switzerland -am test -Dtest=TestSwissDrtSetup -Dsurefire.failIfNoSpecifiedTests=false -Dmatsim.preferLocalDtds=true
```

Check: Maven ends with `BUILD SUCCESS`, and `TestSwissDrtSetup` passes. Some upstream tests fail on their own
(`CLAUDE.md`, *Build, test, run*); this test is not one of them.

Python is needed only for the search driver, whose library is BoTorch (`phase_1/spec.tex`, *Search driver*). The
driver comes with its own Python environment.

## 3. The model (confidential)

The scenario data and the calibrated model are confidential under a data agreement with the Centre for Sustainable
Future Mobility (CSFM) of ETH Zurich. Read the rules in the protocol, section 5, before you copy any file.

You may keep a working copy on your own work computer. To clone over SSH, first add your computer's SSH public key
to your GitLab profile, under SSH Keys. Then:

```text
git lfs install
git clone --branch model-v2 git@gitlab.nccr-automation.ch:zurich-robotaxi/model.git
```

Check: `scenario/zurich_population.xml.gz` takes about 224 MB. A file of about 130 bytes is a Git LFS pointer: the
download did not happen.

## 4. Euler: access and the model

Log in from the ETH network or through the ETH VPN, with your ETH user name and password:

```text
ssh <ETH user name>@euler.ethz.ch
```

Check 1, the connection: on Euler, `my_share_info` lists the shares you may use, and `lquota` lists your storage.
The pilots run on the public share (protocol, section 6).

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

- Tell your coding agent your ETH user name and the socket path. Keep them in your personal settings
  (`.local.yaml`), never in a committed file.
- A command that needs `module load` runs in a login shell: `'bash -l -c "<command>"'` in place of `'<command>'`.
- Keep the socket path short: a long path is refused.
- After you log out of your computer, the socket file stays, and a new agent cannot reuse it: rename or remove the
  old file, then start the agent again.
- Stop the agent at the end: `SSH_AUTH_SOCK=~/.ssh/euler-agent.sock ssh-agent -k`.

### The model and the jar on Euler

Clone the model into your Euler home. Lorenzo gives you a read-only deploy token of your own, with an expiry date;
keep it only on Euler. Never store a personal private key on Euler.

```text
module load stack/2025-06 gcc/12.2.0
module load git-lfs/3.5.1
git lfs install
git clone --branch model-v2 https://<token user name>:<token>@gitlab.nccr-automation.ch/zurich-robotaxi/model.git $HOME/model
```

Check: `$HOME/model/scenario/zurich_population.xml.gz` takes about 224 MB. If it takes about 130 bytes, Git LFS did
not download the large files: tell Lorenzo.

Build the jar on Euler (`phase_1/spec.tex`, *Using Euler*, rule *Build on Euler*). The build takes about 5 minutes
on a login node.

```text
module load stack/2024-06 gcc/12.2.0
module load openjdk/25.0.2_10
module load maven/3.8.4
git clone --depth 1 --branch cmdp_codesign https://github.com/matsim-eth/codesign_zurich.git $HOME/codesign_zurich
cd $HOME/codesign_zurich
mvn -B -Pstandalone -pl switzerland -am package -DskipTests -Drust.router.bundle.skip=true
```

Check: Maven ends with `BUILD SUCCESS`, and `switzerland/target/switzerland.jar` takes about 135 MB.

## 5. Check 2: a short run of the baseline

A run of 2 iterations of the supplied config, on the public share. It took 9.5 minutes on 48 cores and 16.5 GiB
of memory (13 Dec 2026), plus the wait in the queue. Write this job script into a folder of your Scratch, for
example `$SCRATCH/zrt_test/run_test.sbatch`:

```bash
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
  --config-path $HOME/model/scenario/zurich_config.xml \
  --config:controller.outputDirectory $RUN/output \
  --config:controller.lastIteration 1 \
  --config:eqasim:networkCalibration.calibrate agent,subpopulations
```

Submit it from that folder, with `cd $SCRATCH/zrt_test` and `sbatch run_test.sbatch`. Follow it with
`squeue -u $USER`.

Check 2, the baseline works: `sacct -j <job id>` shows the state `COMPLETED`, and `$RUN/output/modestats.csv` has a
row for each of the iterations 0 and 1.

The output contains the synthetic population, so it falls under the data agreement: only authorised people may
hold it, and it is deleted at the end of the project (protocol, section 5). Scratch deletes files after two weeks.

## 6. Read before your first task

- `phase_1/collaboration_protocol.md`: Jira, branches and pull requests, interface changes, the model, Euler.
- `phase_1/spec.tex`: the section *Roles*, and the sections of the components and interfaces that you own.
- `CLAUDE.md`, if you work with Claude Code.

## If a step fails

| Symptom | What to do |
|---|---|
| On Windows, Maven cannot download its dependencies, or Git LFS reports `certificate signed by unknown authority` | Use the Windows certificate store. For Maven, set the environment variable `MAVEN_OPTS` to `-Djavax.net.ssl.trustStoreType=Windows-ROOT`. For the model, clone with `git -c http.sslBackend=schannel clone ...`, then run `git config http.sslBackend schannel` in the clone |
| On Euler, `java` or `mvn` is not found after `module load` | Load the modules in separate commands, as above, and never pipe a `module load` command: the pipe loses the loaded modules |
| The Euler job waits long in the queue | The public share has at most 48 cores per user; `squeue -j <job id>` gives the reason |
| Anything else | Ask Lorenzo, or comment in your Jira task |
