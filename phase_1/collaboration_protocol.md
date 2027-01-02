# Collaboration protocol of phase 1

Status: adopted on 13 Dec 2026; in force since 14 Dec 2026, the end of the setup stage.

This protocol says how we coordinate in Jira, how we work in git, how we fix or change an interface, how we handle the
confidential model, and how we use Euler. The study itself is described in `phase_1/scoping.tex` (the framework)
and `phase_1/spec.tex` (the components and their interfaces).

## 1. Roles

- Who owns which part: `phase_1/spec.tex`, section *Roles*. Three UML views show the owners: the plug-ins in
  `phase_1/architecture_plugins.svg`, and the data objects in `phase_1/architecture_data.svg` and
  `phase_1/architecture_data_results.svg`.
- The owner of a part does its work, decides its implementation and records the choice in `phase_1/spec.tex`.
- When people disagree at an interface, Lorenzo decides how the pipeline and the repository are implemented.
- Two people may exchange a duty by agreement: one asks in a comment of the Jira issue, the other accepts there.
  Then the assignee of the issue changes. If the duty is listed in the spec's table *Roles*, a pull request also
  updates that table and the owners in the diagram.

## 2. Jira: one issue for each piece of work

Site: https://ethz-team-osn2vcp9.atlassian.net, project `ZRT` ("Zurich robotaxi").

Every task carries four marks; the epics group the tasks and carry none:

| Mark | Field | Meaning |
|---|---|---|
| Owner | Assignee | The one person who does the work and answers for it |
| Part of the study | Parent epic | One of the eight epics: scoping file, coordination, spec file, code changes, Euler pipeline, search method, pilot experiments, search campaign and analysis |
| Theme | One theme label | `pipeline`, `search`, `experiments`, `municipality`, `operator`, `people`, `metrics`, `results`, `coordination` |
| Who decides | One decision label | `decide-lorenzo`: Lorenzo decides; `decide-owner`: the assignee decides and records it in the spec; `decide-experiment`: decided when an experiment is designed |

The themes:

| Theme | Covers |
|---|---|
| `pipeline` | run builder, run executor, orchestration of the runs, Euler, storage, the code base and its merges |
| `search` | the search method, the search driver and the budget of runs |
| `experiments` | the pilots, the parameter values of each experiment, the experiment register |
| `municipality` | tax, subsidy, incentives, service area |
| `operator` | fleet, vehicle types, fare, operating cost, depots, rebalancing, service type |
| `people` | mode choice, predictions of the robotaxi service, demand, realism |
| `metrics` | every metric group and the money flows |
| `results` | the report and the results viewer |
| `coordination` | Jira, this protocol, the requirements, the invitations |

- Anyone may open an issue. To ask another person for work, open an issue assigned to them and link it so that it
  *blocks* your own issue: in your own issue, under *Linked work items*, click *Add linked work item*, choose
  *is blocked by*, and pick the new issue. Write `@name` in a comment to notify someone.
- Each issue says when it is done: by the acceptance criteria in the spec, for a code change, or by a line
  "Done when: ...".
- States: *To Do*; *In Progress* from the moment the owner starts the work (for work in git, when the branch is
  created); *Done* when the pull request is merged, or when the decision is recorded. The status button of the
  issue, which shows its current state, changes it.
- Discuss an issue in its comments. A decision is written in the issue as "Decided (name, date): ...", also when
  it was taken elsewhere (in a meeting, by e-mail), and recorded where the issue says (the spec, the scoping file
  or the experiment register).
- No value of the calibrated model goes into Jira: Jira is a cloud service outside ETH (section 5).

## 3. Git and GitHub: always on a branch

Repository: https://github.com/matsim-eth/codesign_zurich, branch `cmdp_codesign`. The repository is public, and
so is every branch pushed to it, at once: a value pushed on a branch is published even if the branch is never
merged.

- Nobody commits on `cmdp_codesign` itself, Lorenzo included. For each issue, start a branch from its latest
  version, named with the issue key:

  ```text
  git switch cmdp_codesign
  git pull
  git switch -c ZRT-<number>-<short-name>
  ```

- Commit messages and pull-request titles follow Conventional Commits and carry the key, for example
  `feat(drt): predict ride times from earlier iterations (ZRT-22)`.
- A pull request merges the branch into `cmdp_codesign`. Push the branch with
  `git push -u origin ZRT-<number>-<short-name>`, then open the pull request at
  `https://github.com/matsim-eth/codesign_zurich/compare/cmdp_codesign...ZRT-<number>-<short-name>?expand=1`.
  Another person reviews it, and the owner of every interface it touches approves it: ask them under *Reviewers*
  in the pull request, and each answers with a review of the type *Approve*. Then Lorenzo merges it.
- The repository is a fork of `eqasim-org/eqasim-java`, so GitHub's own button proposes that repository and its
  branch `main` as the base of a new pull request. The address above sets `matsim-eth/codesign_zurich` and
  `cmdp_codesign` instead.
- Run the tests on your machine before asking for a review: GitHub runs the Java tests only on `develop`.
  The command below runs the tests of `core` and `switzerland`, and does not stop at a failed test. Maven lists the
  failed tests at the end, under *Results*. On `cmdp_codesign`, every test passes or is skipped (30 Dec 2026), so a
  failing test points to your change.

  ```text
  mvn -pl switzerland -am test -B -Dmaven.test.failure.ignore=true -Dmatsim.preferLocalDtds=true
  ```

- For a change of the Python package, run its tests too, in the folder `phase_1/pipeline`: `python -m pytest -q` (its
  README, section 2). GitHub does not run them.
- GitHub makes one check of the Python package. For every pull request that changes `phase_1/pipeline`, it repeats a
  small search of the test game in the container, and compares it with the stored result
  `phase_1/pipeline/container/check_result.yaml`. Merge only when this check is green.
  - When a change of the search or of the libraries changes the result on purpose, the author runs
    `zrt container check --store`, commits the new stored result, and says in the pull request why it changes.
  - The reviewer checks this reason: a new stored result means that every later search changes too.

- A reviewer writes each doubt about some lines as a comment on them: in the tab *Files changed*, move the mouse
  over the line, click the blue icon *Add comment*, and write the doubt. Click *Start a review* for the first
  comment, and *Add review comment* for the next ones. A doubt about the whole pull request goes into the summary
  of the review.
- To send the review, click the green button *Submit review*, write the summary, choose *Request changes* while a
  doubt is open (otherwise *Approve*; *Comment* is selected by default), and click *Submit review*. Until then,
  only the reviewer sees the comments.
- The author answers below each comment, pushes the fixes to the same branch, and asks for a new review with the
  icon *Re-request review* next to the reviewer's name, under *Reviewers*. When a doubt is answered, the reviewer
  who wrote it clicks *Resolve conversation* under it. This is our convention: GitHub lets the author, and anyone
  with write access, resolve a conversation too.
- After the fixes, the reviewer sends a new review of the type *Approve*. Resolving the conversations does not lift
  the state *Changes requested*: GitHub keeps the merge blocked until the reviewer approves. A doubt in the summary
  of a review is not a conversation, so only this state holds it.
- GitHub merges into `cmdp_codesign` only when every conversation on the code is resolved. A pull request based on
  another branch, in a stack, gets this rule when it is retargeted to `cmdp_codesign`.
- In a stack of pull requests, each based on the branch of the one before:
  - a fault that an earlier pull request brought in, and that a later one still has, gets its comment on the
    earlier pull request; the summary of the review of the later one names it;
  - the fixes of a pull request on which others are stacked go into a new pull request at the top of the stack.
    The author answers below each comment with the commit that fixes it.
- Work outside the pull request, such as a fault in other code, goes into a Jira issue (section 4), linked in a
  comment. A decision reached in a review goes into the Jira issue of the pull request, as
  "Decided (name, date): ..." (section 2).
- Comments on a pull request are public, like the repository. A doubt that needs a value of the calibrated model
  is discussed only among the authorised people, in the model store on GitLab (section 5); the comment on GitHub
  says only where.
- Keep branches short. Bring `cmdp_codesign` into your branch often: `git fetch origin`, then
  `git merge origin/cmdp_codesign`.
- Never commit: the folder `data/`, run folders, outputs, `*.local.yaml`, credentials, keys, any value of the
  calibrated model, or a detail of one person's setup (their Euler group, their machine, their paths). This holds
  for commit messages too.
- Commit each `.tex` file with its PDF, and each `.puml` file with its SVG. Build the PDF in `phase_1`, where
  `<name>` is `spec` or `scoping`. Accept it only if the last command prints nothing: then the build has no error,
  no undefined reference, and no line or table that is too wide or too tall.

  ```text
  cd phase_1
  latexmk -pdf <name>.tex
  grep -E "^! |undefined|Overfull|Float too large" <name>.log
  ```

  Render a diagram in `phase_1` with `java -jar <path of the PlantUML jar> -tsvg <name>.puml`, with the variable
  `GRAPHVIZ_DOT` set to Graphviz's `dot` program (`phase_1/requirements.md`). Then open the image and check it: no
  text on an arrow, arrows in straight horizontal and vertical segments, no crossing arrows, each signature on one
  row.

## 4. Fixing or changing an interface

The interfaces are the data objects and the interfaces of the code changes in `phase_1/spec.tex`, also drawn in
the four views of `phase_1/architecture.puml`. The owner of an interface is the owner of the component that writes the
data object, or of the code change.

- **A fix**: the code does not do what the spec says. Open an issue for the owner of that code, linked so that it
  blocks your own issue. No acceptance round is needed.
- **A change**: the interface itself must change. Then:
  1. Open a Jira issue titled "Interface change: <name>", with the theme label of the interface, assigned to its
     owner.
  2. Write in it what changes, why, and which components use the interface (from the spec or the diagram).
     Mention their owners with `@name`.
  3. Each owner of a component that uses the interface answers in the issue: accept, or object with the reason.
     No answer within five working days counts as acceptance.
  4. If nobody objects, one pull request changes the spec, the diagram and any code together. If someone
     objects, Lorenzo decides.
  5. Never change an interface in the code alone.

## 5. The confidential model

The scenario data and the calibrated model are confidential under a data agreement with the Centre for
Sustainable Future Mobility (CSFM) of ETH Zurich. Only the people that CSFM has authorised may hold them.

- The shared store of the model is a private project in the study's group on NCCR Automation's GitLab,
  https://gitlab.nccr-automation.ch, whose members are the authorised people only (`phase_1/spec.tex`, section
  *Using Euler*, rule *Shared model store*; Jira task *Private model repository on GitLab*).
- Large files go into the store with Git LFS: the server refuses any push larger than 100 MiB.
- To change the model, a person works on their own work computer, with their own GitLab account: a branch, the
  change in a new folder of `variants/` (never in `scenario/`, which stays as supplied), then a merge request into
  `main`. Lorenzo merges it and tags the new version (`model-v3`, ...). The store's README gives the steps.
- Each run record names the tag of the model it read, and each run file names the variant it uses.
- On Euler, each person clones a tagged version with a read-only deploy token of their own, with an expiry
  date, which Lorenzo creates. A deploy token can only read: changes never start on Euler.
- An authorised person may keep a working copy of the model on their own work computer.
- Run outputs contain the synthetic population: only authorised people hold them, and they are deleted at the
  end of the project.
- The results of the report's experiments (the metric records, the search results and the tables of the report)
  go to a second private project of the group, `zurich-robotaxi/results`, with the same members; the report
  builder reads them there (`phase_1/spec.tex`, rule *Results store*). The raw run outputs stay on Euler, in a
  private folder without backup (`phase_1/spec.tex`, rule *Raw outputs*). Results
  enter from a work computer, by a merge request that Lorenzo merges; the store's README gives the layout.
- Nothing of the model goes into GitHub or Jira: no file and no value.
- The automatic checks run on GitHub's own computers. They use only the files of this public repository and the test
  game, whose numbers are invented. They never get a file or a value of the model, or a key or a token for Euler or
  GitLab.
- Totals and results computed from the model, such as a count of persons or the gap of a mode share from its
  target, are not values of the model.
- The documents of this repository give rules, never values of the model.
- At the end of the project, every copy is deleted or returned to CSFM.

## 6. Euler and the runs

### Access

- Each person uses their own Euler account, which is strictly personal. ETH members log in with
  `ssh <ETH user name>@euler.ethz.ch`, from the ETH network or through the ETH VPN; the first login creates the
  account.
- A coding agent, such as Claude Code, reaches Euler only through its person's SSH agent, with a key that the
  person unlocks. It never sees a password, a passphrase or a private key (`phase_1/requirements.md`, section 4,
  *Access for a coding agent*).
- A collaborator outside ETH first needs an ETH guest account: their ETH sponsor asks the department's IT support
  group to create it, with the VPN enabled.
- Never store a personal private key on Euler. Cloning the public repository needs no key. For anything more, use
  a deploy key or an access token restricted to the repository, with the fewest rights and an expiry date: for the
  model store, the read-only deploy token of `phase_1/requirements.md`, section 4.
- Personal settings (user name, agent socket, share, paths) go into `phase_1/settings.local.yaml`, your copy of
  the template `phase_1/settings.template.yaml`. Git ignores every file whose name ends in `.local.yaml`.
- Collaborators may belong to different shareholder groups. Each person runs on a share they belong to: the
  public share, or their own group's share. `my_share_info` lists your shares, and a job script names its share in
  the line `#SBATCH --account=<share>`. The pilots run on the public share; the search campaign runs on the share
  of the person who launches it (Jira task *Group share with group storage*).
- Each person keeps their own copy of the scenario on Euler, cloned from a tagged version of the model store into
  `$HOME/nobackup/model`: Euler makes no backup of a folder named `nobackup` (Lorenzo, 30 Dec 2026).
  The run record keeps the tag, so the runs of different people stay comparable.
- Before starting, each person works through `phase_1/requirements.md`: the accounts, the software, the model,
  and two checks on Euler (the login and a short run of the baseline).

### Running an experiment

1. Its row in the experiment register (`phase_1/spec.tex`, section *Experiments*) lists its parameter values
   before its first run.
2. Each run has one run file, the only source of its parameters: nothing is set by hand. In the search campaign,
   the experiment flow writes the run files from the profiles that the search driver chooses.
3. The run builder turns each run file into a run folder. The run executor runs it on Euler, with the personal
   settings of the person who starts it, and writes the run record with the code version.
4. The command `zrt experiment` submits all runs of an experiment as Slurm jobs and writes its results folder.
5. The experiments of the report run in the container from start to end (`zrt experiment --container`;
   `phase_1/pipeline/README.md`, section 3.6), so that every computer can repeat their searches. Pilots, tests and
   trials may run without it. Whoever reviews the merge request of a search into the results store checks this: every
   entry of its file `platforms.yaml` names the same `container`.
6. The providers and the appliers that the experiments of the report use are files of the package
   (`phase_1/pipeline/src/zrt/`), merged into `cmdp_codesign` (Lorenzo, 30 Dec 2026). So the checksum of the code in
   each search result covers them, and a change of them does not stay unseen. A trial may use code outside the package.
7. The metric extraction writes the metric record of each run. The owner of the experiment records its output
   folder and its result in the register.

Details: `phase_1/spec.tex`, section *Using Euler*.

## 7. Changes to this protocol

Anyone may propose a change by pull request; Lorenzo approves it.
