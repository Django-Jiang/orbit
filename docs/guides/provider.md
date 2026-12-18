# Connect private infrastructure

For Slurm, PBS, LSF or Kubernetes, start with the [cluster settings](../../packages/orbit-run/src/orbit/run/providers/cluster/README.md).
To pool machines running Orbit's existing backends, use [Fleet](fleet.md).
For a lab API that allocates Sandboxes, install a Provider alongside `orbit-run` on the Host.
The same Tasks and Harnesses can run on all three.

## Try an installed Provider

The [example package](../../examples/lab-provider/) limits Docker requests to one CPU.
From the Orbit checkout on a Linux Host with rootful Docker, run these commands.

```bash
just dist
uv run --no-project --python 3.12 --find-links ./dist --with ./examples/lab-provider \
  orbit run tests/fixtures/tasks/subagent-smoke --agent oracle --require-reportable \
  --config examples/lab-provider/run.toml
uv run --no-project --python 3.12 --find-links ./dist --with ./examples/lab-provider \
  --with pytest --with pytest-asyncio pytest -q examples/lab-provider/test_provider.py
```

Expect a score of 1. In the episode's `lock.json`, check `resources.effective.provider`
for `lab` and `framework.provider_packages` for the installed version. Bump that version
when changing the implementation so a resumed Run knows to run the Task again.

## Connect your service

1. In your package's [pyproject.toml](../../examples/lab-provider/pyproject.toml), register
   a factory under `[project.entry-points."orbit.providers"]`. Its key must match the
   returned Provider's `name` and `id`. Use a unique lowercase name such as `lab`.
2. Install the trusted package in the Host environment. In the [Run configuration](../../examples/lab-provider/run.toml),
   add `[sandbox.external.lab]` and place `"lab"` in `sandbox.providers`. Orbit passes
   the table as keyword arguments to the factory. Keep secrets on the Host and pass
   environment variable names. Use `["lab", "docker:runc"]` only if Tasks outside lab
   capabilities may run locally.
3. Implement [Provider and Sandbox](../../packages/orbit-core/src/orbit/core/sandbox.py).
   Put limits in `profiles()` and additional constraints in `refusals()`. Check access in
   `preflight()`, verify images in `prepare_image()` and call `await self.accepts(request)`
   before allocating in `create()`. Return a Sandbox reporting the observed allocation
   and image. Release connections in `close()`. If you retain Sandboxes, own their
   `lab:` handles and use the same configuration for `orbit sandbox` commands.
4. Run the [smoke checks](../../examples/lab-provider/test_provider.py), then subclass
   [ProviderConformance](../../packages/orbit-core/src/orbit/core/testkit/provider.py)
   with your Provider and image to exercise the shared contract on your infrastructure.

Orbit normally prepares Linux containers on the Host. To build in a private store,
implement [RecipeProvider](../../packages/orbit-run/src/orbit/run/image_recipes.py).
Supply `architecture` and `prepare_recipe(recipe)`, returning the prepared image and a
cache-hit flag. Orbit supplies a pinned reference or build context for each role.

A Provider controls Sandboxes. A new scheduler that runs an entire episode as a batch
job, or a remote VM image builder, still needs engine integration.
