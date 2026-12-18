"""Run a small part of Orbit's shared contract against the installed example."""

from pathlib import Path

import pytest

from orbit.core.config import load_run_config
from orbit.core.sandbox import ImageRef
from orbit.core.testkit import ProviderConformance
from orbit.run.providers import ProviderRegistry


@pytest.mark.asyncio
async def test_lab() -> None:
    settings = load_run_config(run_path=Path(__file__).with_name("run.toml"))
    providers = ProviderRegistry(settings)
    try:
        checks = ProviderConformance()
        checks.provider = providers.get("lab")
        checks.image = ImageRef(
            kind="container", reference="ghcr.io/agentslastexam/container-ubuntu22-base:0.1.3"
        )
        await checks.test_declares_profiles()
        await checks.test_ready_sandbox_reports_observed_image_and_resources()
        await checks.test_exec_reports_exit_codes_and_streams()
        await checks.test_file_round_trip()
    finally:
        await providers.close()
