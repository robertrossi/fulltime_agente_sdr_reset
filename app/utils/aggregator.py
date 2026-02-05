from schemas.lead_state import LeadState
from schemas.lead_qualification import QualificationSignal


def apply_signal(state: LeadState, signal: QualificationSignal) -> LeadState:
    """
    Aplica um QualificationSignal no estado atual do lead.
    """
    data = state.model_dump()
    data[signal.campo] = signal.valor
    return LeadState(**data)
