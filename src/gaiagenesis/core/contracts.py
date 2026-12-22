"""Canonical GAIAGENESIS status and receipt types."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ExecutionProfile(str, Enum):
    ARCH_EXPLORE = "ARCH_EXPLORE"


class EvidenceStatus(str, Enum):
    NOT_ASSESSED = "NOT_ASSESSED"
    IMPLEMENTED = "IMPLEMENTED"
    TESTED = "TESTED"
    CALIBRATED = "CALIBRATED"
    VALIDATED_WITHIN_DECLARED_DOMAIN = "VALIDATED_WITHIN_DECLARED_DOMAIN"


class ModuleStatus(str, Enum):
    IMPLEMENTED = "IMPLEMENTED"
    TESTED = "TESTED"
    CALIBRATED = "CALIBRATED"
    VALIDATED = "VALIDATED"


class NumericalStatus(str, Enum):
    OK = "OK"
    FAILED = "FAILED"


@dataclass(frozen=True)
class RunManifest:
    execution_profile: ExecutionProfile = ExecutionProfile.ARCH_EXPLORE
    evidence_statuses: dict[str, EvidenceStatus] = field(default_factory=dict)
    module_statuses: dict[str, ModuleStatus] = field(default_factory=dict)
    claim_statuses: dict[str, EvidenceStatus] = field(default_factory=dict)
    numerical_status: NumericalStatus = NumericalStatus.OK
    code_revision: str | None = None
    code_source_hash: str | None = None
    configuration_hash: str | None = None
    data_ids: tuple[str, ...] = ()
    provenance_source: str | None = None
    provenance_metadata: dict[str, Any] = field(default_factory=dict)
    solver: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "execution_profile": self.execution_profile.value,
            "evidence_statuses": {k: v.value for k, v in self.evidence_statuses.items()},
            "module_statuses": {k: v.value for k, v in self.module_statuses.items()},
            "claim_statuses": {k: v.value for k, v in self.claim_statuses.items()},
            "numerical_status": self.numerical_status.value,
            "code_revision": self.code_revision,
            "code_source_hash": self.code_source_hash,
            "configuration_hash": self.configuration_hash,
            "data_ids": list(self.data_ids),
            "provenance_source": self.provenance_source,
            "provenance_metadata": dict(self.provenance_metadata),
            "solver": dict(self.solver),
        }
