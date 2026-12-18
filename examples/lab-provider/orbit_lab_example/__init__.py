"""A lab with Docker hosts that admit only small CPU requests."""

from orbit.core.capability import CapabilityProfile
from orbit.core.errors import ConfigError
from orbit.run.providers.docker import DockerProvider


class LabProvider(DockerProvider):
    name = "lab"

    def __init__(self, *, max_cpus: int) -> None:
        if type(max_cpus) is not int or max_cpus < 1:
            raise ConfigError("sandbox.external.lab.max_cpus must be a positive integer")
        super().__init__()
        self.max_cpus = max_cpus

    @property
    def id(self) -> str:
        return self.name

    async def profiles(self) -> tuple[CapabilityProfile, ...]:
        return tuple(
            profile.model_copy(update={"max_cpus": self.max_cpus})
            for profile in await super().profiles()
        )

    async def list_retained(self) -> list[dict[str, object]]:
        # Docker owns the docker: handles and already lists them on this Host.
        return []
