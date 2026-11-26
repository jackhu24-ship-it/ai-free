# -*- coding: utf-8 -*-
"""PHANToM Grid - MOD_74_MACRO_TOPOLOGY_COMPACTOR: TopologyCompressor (Track B Engine).

Categorizes raw modules into standard three-box macro architecture:
[External_Ingress] -> [PHANToM_Sovereign_Kernel] -> [High_Value_Output].
"""

from typing import Dict, List


class TopologyCompressor:
    """Track B Engine clustering raw architectures into 3-box macro flows."""

    def __init__(self):
        pass

    def cluster_raw_architecture(self, full_module_list: List[str]) -> Dict[str, List[str]]:
        """Clusters all scattered modules into 3 standard macro blocks."""
        clustered: Dict[str, List[str]] = {
            "External_Ingress": [],
            "PHANToM_Sovereign_Kernel": [],
            "High_Value_Output": [],
        }
        for mod in full_module_list:
            mod_lower = mod.lower()
            if any(k in mod_lower for k in ["input", "data", "sensor", "api", "ingress"]):
                clustered["External_Ingress"].append(mod)
            elif any(k in mod_lower for k in ["output", "action", "settlement", "result", "egress"]):
                clustered["High_Value_Output"].append(mod)
            else:
                clustered["PHANToM_Sovereign_Kernel"].append(mod)
        return clustered
