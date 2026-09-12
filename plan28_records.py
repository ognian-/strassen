#!/usr/bin/env python3
"""Public immutable-record surface for the bounded Plan-28 campaign.

The implementation keeps the algebra, paused handoff, bridge/chart, replay,
and analysis records in focused modules.  This file is the stable import
surface promised by ``plan-28.md``; it deliberately contains no I/O or search
logic.
"""

from plan28_analysis_records import (
    Plan28AnalysisRecordError, Plan28Measurements, Plan29Decision,
)
from plan28_bridge_records import (
    BRIDGE_DISPOSITIONS, BridgeAtlas, BridgeNode, BridgeOutcome,
    BridgePresentation, ChartAmbiguity, ChartPreimage, FilteredChartAtlas,
    FilteredChartItem, Plan28BridgeRecordError,
)
from plan28_handoff_records import (
    FrozenDatabase, FrozenDemand, FrozenSelector, FrozenTable,
    Plan27PausedHandoff, Plan28HandoffRecordError,
)
from plan28_port_records import (
    CausalDecoder, GaugeSlice, PivotBlock, Plan28PortRecordError, PortAddress,
    PortFamily, RationalFunction, SparsePolynomial, SymbolicRankOneTerm,
)
from u3_plan28_replay import (
    Plan28BridgeReplay, Plan28PrefixReplay, Plan28ReplayError,
)


__all__ = [
    "BRIDGE_DISPOSITIONS", "BridgeAtlas", "BridgeNode", "BridgeOutcome",
    "BridgePresentation", "CausalDecoder", "ChartAmbiguity",
    "ChartPreimage", "FilteredChartAtlas", "FilteredChartItem",
    "FrozenDatabase", "FrozenDemand", "FrozenSelector", "FrozenTable",
    "GaugeSlice", "PivotBlock", "Plan27PausedHandoff",
    "Plan28AnalysisRecordError", "Plan28BridgeRecordError",
    "Plan28BridgeReplay", "Plan28HandoffRecordError", "Plan28Measurements",
    "Plan28PortRecordError", "Plan28PrefixReplay", "Plan28ReplayError",
    "Plan29Decision", "PortAddress", "PortFamily", "RationalFunction",
    "SparsePolynomial", "SymbolicRankOneTerm",
]
