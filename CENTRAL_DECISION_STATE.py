# -*- coding: utf-8 -*-
"""
CENTRAL_DECISION_STATE - Single Source of Truth for Next Goal Decisions
========================================================================

Structure that holds all final decision fields. Replaces scattered writes.
All layers produce SUGGESTIONS. Central builder integrates them.
Render reads ONLY from this state.

Design Principles:
  1. ONE source of truth (no duplicate final labels)
  2. All fields immutable after builder finalizes
  3. Trace fields show why each decision was made
  4. Conflicts detected and logged before finalization
  5. Repair is surface-level suggestion, not state rewrite
"""

from typing import List, Tuple, Optional, Dict, Any


class CENTRAL_DECISION_STATE:
    """
    Unified decision state - single source of truth for all next-goal decisions.
    
    All decision layers feed SUGGESTIONS into builder.
    Only builder writes final fields.
    Render reads ONLY from this state.
    """

    def __init__(self):
        # ===== FINAL DECISION LABEL =====
        self.final_label = "NO SIGNAL"  # ENTRY / MICRO ENTRY / VERY_CLOSE WATCH / GOAL RISK WATCH / WATCH / NO SIGNAL / NO BET — LOCK
        self.final_label_reason = ""  # Why this label was chosen
        self.final_label_source = "NONE"  # Which layer: V1 / V2 / PROB / PERM / GUARD / FUSION / REPAIR
        
        # ===== ENTRY GATE =====
        self.entry_state = "NO"  # YES / NO / MICRO / BLOCKED
        self.entry_allowed = False  # Boolean: can entry be open
        self.entry_blockers = []  # Hard blockers (must be cleared to allow entry)
        self.entry_warnings = []  # Soft warnings (logged but don't block)
        
        # ===== BET SIDE & STAKE =====
        self.bet_side = "—"  # HOME / AWAY / BOTH / — (only if entry_allowed=True)
        self.stake = 0.0  # 0 / 0.25 (micro) / 1.0 (full)
        self.stake_reason = ""  # Why this stake level
        self.stake_source = "NONE"  # P10_STRENGTH / LADDER / V2 / RULE
        
        # ===== SIDE DETERMINATION =====
        self.active_risk_side = "—"  # HOME / AWAY / BOTH / — (from fresh pressure/prob/baseline)
        self.active_risk_side_source = "NONE"  # FRESH_PRESSURE / PROBABILITY / BASELINE / HISTORY
        self.active_risk_confidence = 0.0  # How confident in this side
        
        # ===== WATCH SIDE (for goal risk watch) =====
        self.active_watch_side = "—"  # HOME / AWAY / BOTH / — (what to watch for)
        self.watch_side_reason = ""  # Why watching this side
        
        # ===== ENTRY SIDE (what entry WOULD bet if allowed) =====
        self.active_entry_side = "—"  # HOME / AWAY / BOTH / — (requested entry side)
        self.entry_side_source = "NONE"  # CSV / FRESH / BASELINE / COUNTER / TRAILING
        
        # ===== ETA (goal timing - SEPARATE FROM BET SIDE) =====
        self.eta_active_side = "—"  # HOME / AWAY / BOTH / — (for ETA timing, NOT entry)
        self.eta_core = (0, 0)  # (min_min, max_min) core window
        self.eta_wide = (0, 0)  # (min_min, max_min) wide window
        self.eta_confidence = 0.0  # Confidence in ETA prediction
        self.eta_reason = ""  # Why this ETA
        
        self.window_active = False  # Is ETA window calculated and valid
        
        # ===== BLOCKERS & WARNINGS =====
        self.hard_blockers = []  # Entry cannot open if any present
        self.soft_blockers = []  # Logged but soft (non-binding)
        
        # ===== CONFLICT TRACKING =====
        self.state_conflicts = []  # Conflicts detected before repair
        self.state_conflicts_after_repair = []  # Conflicts after repair attempt
        self.repair_count = 0  # Number of repair cycles
        self.repair_applied = []  # List of repairs executed (names/reasons)
        
        # ===== TRACE & EXPLANATION =====
        self.trace_final_reason = ""  # User-facing reason (for display)
        self.trace_entry_layer = ""  # Entry gate decision trace
        self.trace_side_source = ""  # Side decision trace
        self.trace_eta_source = ""  # ETA decision trace
        
        # ===== CONSISTENCY & VALIDATION =====
        self.render_consistency = 0  # 0 = clean, 1+ = conflict count
        self.is_trusted = False  # Passed all validators
        self.hard_stop_reason = ""  # If untrusted, why
        
        # ===== DECISION RANKING =====
        self.decision_rank = "NO_SIGNAL"  # LOCKED > ENTRY > MICRO_ENTRY > VERY_CLOSE > WATCH > NO_SIGNAL
        self.decision_rank_score = 0  # Numeric score for ranking
        
        # ===== METADATA =====
        self.decision_timestamp = None  # When finalized
        self.decision_round = 0  # Which repair round finalized
        self.builder_version = "PHASE_2_CENTRAL"
        self.comment = ""  # Debug comment

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dict for logging/inspection."""
        return {
            "final_label": self.final_label,
            "final_label_reason": self.final_label_reason,
            "final_label_source": self.final_label_source,
            "entry_state": self.entry_state,
            "entry_allowed": self.entry_allowed,
            "entry_blockers": self.entry_blockers,
            "entry_warnings": self.entry_warnings,
            "bet_side": self.bet_side,
            "stake": self.stake,
            "stake_reason": self.stake_reason,
            "stake_source": self.stake_source,
            "active_risk_side": self.active_risk_side,
            "active_risk_side_source": self.active_risk_side_source,
            "active_risk_confidence": self.active_risk_confidence,
            "active_watch_side": self.active_watch_side,
            "watch_side_reason": self.watch_side_reason,
            "active_entry_side": self.active_entry_side,
            "entry_side_source": self.entry_side_source,
            "eta_active_side": self.eta_active_side,
            "eta_core": self.eta_core,
            "eta_wide": self.eta_wide,
            "eta_confidence": self.eta_confidence,
            "eta_reason": self.eta_reason,
            "window_active": self.window_active,
            "hard_blockers": self.hard_blockers,
            "soft_blockers": self.soft_blockers,
            "state_conflicts": self.state_conflicts,
            "state_conflicts_after_repair": self.state_conflicts_after_repair,
            "repair_count": self.repair_count,
            "repair_applied": self.repair_applied,
            "trace_final_reason": self.trace_final_reason,
            "trace_entry_layer": self.trace_entry_layer,
            "trace_side_source": self.trace_side_source,
            "trace_eta_source": self.trace_eta_source,
            "render_consistency": self.render_consistency,
            "is_trusted": self.is_trusted,
            "hard_stop_reason": self.hard_stop_reason,
            "decision_rank": self.decision_rank,
            "decision_rank_score": self.decision_rank_score,
            "decision_round": self.decision_round,
        }

    def from_dict(self, data: Dict[str, Any]) -> None:
        """Load state from dict."""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def __repr__(self) -> str:
        return (
            f"CENTRAL_DECISION_STATE("
            f"final={self.final_label}, "
            f"entry={self.entry_state}, "
            f"bet={self.bet_side}, "
            f"stake={self.stake}, "
            f"side={self.active_risk_side}, "
            f"eta_side={self.eta_active_side}, "
            f"trusted={self.is_trusted})"
        )


def build_central_decision_state(
    v1_signal: Optional[Dict] = None,
    v2_signal: Optional[Dict] = None,
    prob_signal: Optional[Dict] = None,
    perm_signal: Optional[Dict] = None,
    guard_signal: Optional[Dict] = None,
    history_signal: Optional[Dict] = None,
    fusion_signal: Optional[Dict] = None,
) -> CENTRAL_DECISION_STATE:
    """
    Build the central decision state from all suggestion layers.
    
    Each layer produces suggestions (not direct overwrites).
    Builder integrates them using priority rules.
    
    Priority order (descending):
      1. HARD GUARD (kill game / lock / red card)
      2. COUNTER_ENTRY (if set, overrides all)
      3. V2 DECISION (score-based engine)
      4. V1 DECISION (rule-based engine)
      5. PROBABILITY LAYER (fast-risk, P10/P15)
      6. PERMUTATION BOOST (if aligned with ARS)
      7. HISTORY / FUSION (background context)
    
    Args:
        v1_signal: V1 bet_engine output {final_bet, ng_conf, entry_conf, side, stake, ...}
        v2_signal: V2 decision {final_label, entry_state, bet_side, stake, side, eta_side, ...}
        prob_signal: Probability layer {p5, p10, p15, side, decision_tier, ...}
        perm_signal: Permutation boost {best_scenario, p10_boost, side, strength, ...}
        guard_signal: Global guards {hard_stop, reason, override_side, override_entry, ...}
        history_signal: History layer {side_trend, power_gap, confirm, ...}
        fusion_signal: Fusion layer {fused_side, fused_confidence, fused_entry_ok, ...}
    
    Returns:
        CENTRAL_DECISION_STATE: Finalized unified state
    """
    state = CENTRAL_DECISION_STATE()
    
    # Collect all signals
    signals = {
        "V1": v1_signal or {},
        "V2": v2_signal or {},
        "PROB": prob_signal or {},
        "PERM": perm_signal or {},
        "GUARD": guard_signal or {},
        "HISTORY": history_signal or {},
        "FUSION": fusion_signal or {},
    }
    
    # ===== STEP 1: HARD GUARDS (KILL GAME / LOCK / RED CARD) =====
    guard = signals.get("GUARD", {})
    if guard.get("hard_stop"):
        state.final_label = "NO BET — LOCK"
        state.final_label_reason = guard.get("hard_stop_reason", "Hard guard activated")
        state.final_label_source = "GUARD"
        state.entry_allowed = False
        state.entry_blockers = [guard.get("hard_stop_reason", "HARD_GUARD")]
        state.bet_side = "—"
        state.stake = 0.0
        state.is_trusted = False
        state.hard_stop_reason = guard.get("hard_stop_reason", "Hard guard")
        state.render_consistency = 1
        return state
    
    # ===== STEP 2: COUNTER_ENTRY (has absolute priority) =====
    counter_side = guard.get("counter_entry_side")
    counter_enabled = guard.get("counter_entry_enabled", False)
    if counter_enabled and counter_side in ("HOME", "AWAY"):
        state.active_entry_side = counter_side
        state.entry_side_source = "COUNTER_ENTRY"
        state.bet_side = counter_side
        state.entry_allowed = True
        state.entry_state = "YES"
        state.stake = 1.0
        state.stake_reason = "Counter entry (absolute priority)"
        state.final_label_source = "GUARD_COUNTER"
    
    # ===== STEP 3: V2 DECISION (score-based engine) =====
    v2 = signals.get("V2", {})
    if v2.get("decision_label") and not counter_enabled:
        state.final_label = v2.get("decision_label", "NO SIGNAL")
        state.final_label_reason = v2.get("decision_reason", "V2 decision")
        state.final_label_source = "V2"
        state.entry_state = v2.get("entry_state", "NO")
        state.entry_allowed = v2.get("entry_allowed", False)
        state.entry_blockers = v2.get("entry_blockers", [])
        state.entry_warnings = v2.get("entry_warnings", [])
        state.active_risk_side = v2.get("side", "—")
        state.active_risk_side_source = "V2"
        state.active_risk_confidence = v2.get("side_confidence", 0.0)
        state.eta_active_side = v2.get("eta_side", "—")
        state.eta_core = v2.get("eta_core", (0, 0))
        state.eta_wide = v2.get("eta_wide", (0, 0))
        state.eta_confidence = v2.get("eta_confidence", 0.0)
        state.window_active = v2.get("window_active", False)
    
    # ===== STEP 4: V1 DECISION (if V2 not available) =====
    if not v2.get("decision_label"):
        v1 = signals.get("V1", {})
        if v1.get("final_bet") or v1.get("ng_conf"):
            state.final_label = v1.get("final_label", "NO SIGNAL")
            state.final_label_reason = v1.get("final_reason", "V1 decision")
            state.final_label_source = "V1"
            state.entry_state = v1.get("entry_state", "NO")
            state.entry_allowed = v1.get("entry_allowed", False)
            state.active_risk_side = v1.get("side", "—")
            state.active_risk_side_source = "V1"
    
    # ===== STEP 5: PROBABILITY LAYER (P10/P15 fast-risk) =====
    prob = signals.get("PROB", {})
    if prob.get("prob_decision_tier") and state.entry_state == "NO":
        # Can only boost watch/no-signal, not entry
        if prob.get("prob_decision_tier") in ("ENTRY_READY", "VERY_CLOSE"):
            state.final_label = f"VERY_CLOSE WATCH — {prob.get('side', '?')}"
            state.final_label_source = "PROB_LAYER"
            state.entry_warnings.append("PROB_LAYER_SUGGESTS_ENTRY_READY")
    
    # ===== STEP 6: PERMUTATION BOOST (if aligned with ARS) =====
    perm = signals.get("PERM", {})
    if perm.get("best_scenario") and state.active_risk_side in ("HOME", "AWAY"):
        perm_side = perm.get("side")
        if perm_side == state.active_risk_side and perm.get("strength", 0) > 0.6:
            if state.entry_state == "NO":
                state.final_label = f"VERY_CLOSE WATCH — {perm_side}"
                state.final_label_source = "PERM_BOOST"
    
    # ===== STEP 7: ACTIVE WATCH SIDE / ENTRY SIDE =====
    # If no explicit entry side, use active_risk_side
    if state.active_entry_side == "—" and state.active_risk_side != "—":
        state.active_entry_side = state.active_risk_side
        state.entry_side_source = "ACTIVE_RISK_FALLBACK"
    
    # ===== STEP 8: HISTORY / FUSION (background context only) =====
    history = signals.get("HISTORY", {})
    fusion = signals.get("FUSION", {})
    # History/fusion typically inform side/confidence, not override final label
    if history.get("side_trend"):
        state.trace_side_source += f" | HISTORY:{history.get('side_trend')}"
    
    # ===== INVARIANT CHECKS =====
    # LAW1: if entry_allowed=NO, then bet_side=— and stake=0
    if not state.entry_allowed:
        state.bet_side = "—"
        state.stake = 0.0
    
    # LAW2: if stake>0, then entry_allowed=YES
    if state.stake > 0 and not state.entry_allowed:
        state.entry_warnings.append("INVARIANT_VIOLATION_LAW2")
        state.stake = 0.0
    
    # LAW3: if entry_state=YES, then bet_side must be HOME/AWAY
    if state.entry_state in ("YES", "MICRO") and state.bet_side == "—":
        state.entry_warnings.append("INVARIANT_VIOLATION_LAW3")
        state.entry_state = "NO"
    
    # LAW4: if FINAL contains "WATCH", entry_state must be NO
    if "WATCH" in state.final_label and state.entry_state in ("YES", "MICRO"):
        state.entry_warnings.append("WATCH_WITH_ENTRY_CONFLICT")
        state.entry_state = "NO"
        state.bet_side = "—"
        state.stake = 0.0
    
    # LAW5: ETA_ACTIVE_SIDE is independent of BET_SIDE (valid state)
    # GOAL RISK WATCH — BOTH with ETA_SIDE=HOME_LEAN is valid
    # Only conflict if both are set AND entry_allowed=True but no match
    
    # ===== FINALIZATION =====
    state.decision_rank = _compute_decision_rank(state)
    state.is_trusted = (state.render_consistency == 0 and len(state.hard_blockers) == 0)
    
    if not state.is_trusted:
        if not state.hard_stop_reason:
            if state.hard_blockers:
                state.hard_stop_reason = f"BLOCKERS:{','.join(state.hard_blockers)}"
            elif state.render_consistency > 0:
                state.hard_stop_reason = f"CONFLICTS:{state.render_consistency}"
    
    return state


def _compute_decision_rank(state: CENTRAL_DECISION_STATE) -> str:
    """Compute decision rank based on final_label."""
    if "LOCK" in state.final_label:
        return "LOCKED"
    elif state.entry_state == "YES":
        return "ENTRY"
    elif state.entry_state == "MICRO":
        return "MICRO_ENTRY"
    elif "VERY_CLOSE" in state.final_label:
        return "VERY_CLOSE_WATCH"
    elif "WATCH" in state.final_label or "PRE-WARNING" in state.final_label:
        return "WATCH"
    else:
        return "NO_SIGNAL"
