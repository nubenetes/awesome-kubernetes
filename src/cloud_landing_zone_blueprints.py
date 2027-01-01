"""Canonical V2 Architectural Blueprints registry facade (pure stdlib).

Aggregates domain-partitioned modules under ``src/blueprints_data/`` so the
portal preserves 100% backward compatibility with
``from src.cloud_landing_zone_blueprints import CLOUD_LANDING_ZONE_BLUEPRINTS``
while keeping each content module focused and maintainable.
"""

from src.blueprints_data.ai_and_agents import BLUEPRINTS as _AI_AND_AGENTS
from src.blueprints_data.cloud_and_sovereign import BLUEPRINTS as _CLOUD_AND_SOVEREIGN
from src.blueprints_data.data_and_engineering import BLUEPRINTS as _DATA_AND_ENGINEERING
from src.blueprints_data.iac_gitops_delivery import BLUEPRINTS as _IAC_GITOPS_DELIVERY
from src.blueprints_data.kubernetes_and_containers import BLUEPRINTS as _KUBERNETES_AND_CONTAINERS
from src.blueprints_data.observability_security_net import BLUEPRINTS as _OBSERVABILITY_SECURITY_NET

_MERGED = {}
for _part in (
    _AI_AND_AGENTS,
    _CLOUD_AND_SOVEREIGN,
    _DATA_AND_ENGINEERING,
    _IAC_GITOPS_DELIVERY,
    _KUBERNETES_AND_CONTAINERS,
    _OBSERVABILITY_SECURITY_NET,
):
    _overlap = set(_MERGED.keys()) & set(_part.keys())
    if _overlap:
        raise ValueError(f"Duplicate blueprint category keys across modules: {sorted(_overlap)}")
    _MERGED.update(_part)

CLOUD_LANDING_ZONE_BLUEPRINTS = {k: _MERGED[k] for k in sorted(_MERGED.keys())}
