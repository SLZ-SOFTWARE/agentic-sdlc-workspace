import pytest
from agentic_sdlc.models import Refinement,WorkflowState
from agentic_sdlc.store import StateStore

def refinement():
    return Refinement(issue_key="APP-1",problem="p",functional_requirements=[],non_functional_requirements=[],acceptance_criteria=[],dependencies=[],technical_impacts=[],potentially_affected_components=[],implementation_strategy="s",test_strategy="t",risks=[],complexity="low")
def test_implementation_blocked_until_refinement_approval(tmp_path):
    store=StateStore(tmp_path/"state.db"); eid=store.create("APP-1")
    with pytest.raises(ValueError): store.transition(eid,WorkflowState.IMPLEMENTING)
    store.save_refinement(eid,refinement()); assert store.get_state(eid)==WorkflowState.AWAITING_REFINEMENT_APPROVAL
    assert store.approve_refinement(eid,approved_by="human",approved=True)==WorkflowState.IMPLEMENTING
def test_ready_to_push_requires_final_approval(tmp_path):
    store=StateStore(tmp_path/"state.db"); eid=store.create("APP-1"); store.save_refinement(eid,refinement()); store.approve_refinement(eid,approved_by="human",approved=True); store.transition(eid,WorkflowState.VALIDATING); store.transition(eid,WorkflowState.AWAITING_FINAL_APPROVAL)
    with pytest.raises(ValueError,match="Final human approval"): store.transition(eid,WorkflowState.READY_TO_PUSH)
def test_refinement_must_be_saved_once_and_in_discovered_state(tmp_path):
    store=StateStore(tmp_path/"state.db"); eid=store.create("APP-1"); store.save_refinement(eid,refinement())
    with pytest.raises(ValueError): store.save_refinement(eid,refinement())
