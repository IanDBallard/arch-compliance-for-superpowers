"""The host contract: where a host keeps the gate's records.

A host declares two storage locations in its ADR declaration file (located by
``acf.repo.ADR_REL``). Its doctrine is not declared: it is the host's
architecture doctrine document (``acf.repo.ARCH_REL``) and the documents that
file points to, which must exist before any review runs.
"""
from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator

from acf.adr.contract import PosixStr
from acf.loader import load_model_file, require_file
from acf.repo import ADR_REL, ARCH_REL


class AdrHostConfig(BaseModel):
    """The host values the gate cannot derive: two storage locations and one policy value."""

    model_config = ConfigDict(extra="forbid")

    runs_dir: PosixStr = Field(min_length=1)
    ledger_path: PosixStr = Field(min_length=1)
    max_full_runs: int = Field(ge=1, strict=True)   # full blind runs per spec before the owner decides

    @model_validator(mode="before")
    @classmethod
    def _declared(cls, data: object) -> object:
        # Declared, never defaulted: a missing value fails loud and names the remedy.
        if isinstance(data, dict) and "max_full_runs" not in data:
            raise ValueError(
                "max_full_runs is not declared; run /acf-setup (step 6d) to declare it"
            )
        return data


def load_host_config(repo: Path) -> AdrHostConfig:
    """Refuse a host without its doctrine document, then load its declaration."""
    require_file(repo / ARCH_REL, subject="doctrine document")
    return load_model_file(
        repo / ADR_REL, AdrHostConfig, subject="ADR host config", fmt="yaml"
    )
