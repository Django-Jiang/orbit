# Orbit

**Turn real work on a computer into a repeatable agent experiment.**

Orbit is the agent evaluation and rollout infrastructure for **Agents’ Last Exam**
and the **OpenRSI Index**.

Give an agent ten minutes to repair a spreadsheet or three days to improve a model
across GPU nodes. A Task defines the machine, the rules and
[how to check the work](docs/why-orbit.md#one-experiment). Orbit prepares an isolated
workspace, runs the agent, verifies the result and releases the resources. You keep
the submitted files you specify and the evidence behind the score.

[Quickstart](#quickstart) · [Set up a machine](docs/guides/setup.md) · [Why Orbit](docs/why-orbit.md) · [Documentation](docs/README.md) · [Roadmap](ROADMAP.md)

## One Task, many ways to run it

| What you need | How Orbit handles it |
|---|---|
| Bring an existing benchmark | Reuse the images and tests of [compatible Harbor Tasks](docs/why-orbit.md#coming-from-harbor). Compare agents through a [shared lifecycle](docs/specs/autonomous-harness.md) and export Harbor ATIF trajectories. |
| Control what agents can access | Set network rules by phase, keep model keys on the Host and [grade submitted files in a clean Sandbox](docs/specs/security.md). A Provider must enforce the requested network policy or refuse the Task. |
| Run many trials in parallel | [Fleet](docs/why-orbit.md#many-trials-across-a-fleet) pools Linux servers, cloud VMs and Macs. It matches each Sandbox to a capable machine and weighs queue time against the cost of preparing its image. |
| Run one large experiment | Use [Slurm or Kubernetes](docs/why-orbit.md#one-experiment-across-jobs) for GPU work. Slurm can give a single agent multiple nodes. |
| Recover long runs | [Reuse completed episodes](docs/why-orbit.md#when-work-stops) after an interruption. Before a job expires, Orbit can [move files and a compatible agent session](docs/specs/episode-protocol.md#moves) to the next job with the remaining budget. |
| Check whether an agent improved | Give [validation feedback](docs/specs/task-authoring.md#validation) between turns, then grade the final submission on hidden tests. [Inspect the evidence](docs/why-orbit.md#inspect-a-result) for what ran and what earned credit. |

## Quickstart

On Linux x86-64 with Git, [uv](https://docs.astral.sh/uv/), [just](https://just.systems/)
and Docker Engine with Buildx and [Orbit's gVisor build](images/runtimes/gvisor/README.md#install-on-a-host),
run the following from a fresh checkout. No model key is needed.
**New machine or coding agent?** Start with the [setup guide](docs/guides/setup.md)
for installation, rootless Podman, clusters and alternatives.

```bash
git clone https://github.com/AgentsLastExam/orbit.git
cd orbit
just bootstrap
uv run orbit new-task runs/hello
provider=docker:gvisor
uv run orbit run runs/hello --agent oracle --run-id first --set "sandbox.providers=[\"$provider\"]"
uv run orbit run runs/hello --agent nop --run-id empty --set "sandbox.providers=[\"$provider\"]"
```

Open `runs/hello/instruction.md`. The Task asks for a file containing `hello`.
The reference solution (`oracle`) writes it and earns **1**. The idle agent (`nop`)
does nothing and earns **0**. Both episodes complete. Repeat the first run command
unchanged and Orbit prints `skip` for the completed episode.

In the printed episode directory, read `result.json` for status and rewards,
`verification.json` for the check, and `lock.json` for what ran. Expect a
`not reportable` warning because the example is uncommitted. Use a fetchable,
versioned Task and `--require-reportable` for a
[research run](docs/why-orbit.md#inspect-a-result).

## Run an agent

Choose a [Harness](packages/orbit-run/src/orbit/run/harnesses/README.md) and configure
its Host credentials using [environment variables](.env.example) or a
[subscription login](docs/guides/subscription-auth.md). This command uses a model.

```bash
uv run orbit run runs/hello --agent claude-code --model claude-sonnet-5 \
  --set "sandbox.providers=[\"$provider\"]"
```

## Where to go next

| Goal | Start here |
|---|---|
| Decide whether to adopt Orbit | [A researcher's guide, including Harbor tradeoffs and a migration trial](docs/why-orbit.md) |
| Build a benchmark | [Task design](docs/specs/task-quality-standard.md) · [Task format](docs/specs/task-authoring.md) · [Verification API](packages/orbit-verify/README.md) |
| Run on your infrastructure | [Provider choices](docs/guides/setup.md) · [Fleet](docs/guides/fleet.md) · [Clusters](packages/orbit-run/src/orbit/run/providers/cluster/README.md) · [macOS](docs/guides/macos-orchard.md) |
| Develop Orbit | [Engine map](packages/orbit-run/README.md) · [Public contracts](packages/orbit-core/README.md) · [Development workflow](docs/guides/development.md) · [Agent instructions](AGENTS.md) |
