"""SQLite state and audit persistence."""
from __future__ import annotations
import sqlite3, uuid
from pathlib import Path
from .models import Refinement, WorkflowState

class StateStore:
    def __init__(self, path: str | Path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self._connect() as db:
            db.executescript("CREATE TABLE IF NOT EXISTS executions(id TEXT PRIMARY KEY,issue_key TEXT NOT NULL,state TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS refinements(execution_id TEXT PRIMARY KEY REFERENCES executions(id),payload TEXT NOT NULL); CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY,execution_id TEXT NOT NULL REFERENCES executions(id),gate TEXT NOT NULL,approved_by TEXT NOT NULL,approved INTEGER NOT NULL,comment TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,execution_id TEXT NOT NULL REFERENCES executions(id),event TEXT NOT NULL,detail TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);")
    def _connect(self):
        db=sqlite3.connect(self.path); db.row_factory=sqlite3.Row; return db
    def create(self,issue_key: str)->str:
        eid=str(uuid.uuid4())
        with self._connect() as db: db.execute("INSERT INTO executions(id,issue_key,state) VALUES(?,?,?)",(eid,issue_key,WorkflowState.DISCOVERED.value))
        return eid
    def get_state(self,eid: str)->WorkflowState:
        with self._connect() as db: row=db.execute("SELECT state FROM executions WHERE id=?",(eid,)).fetchone()
        if row is None: raise KeyError(eid)
        return WorkflowState(row["state"])
    def save_refinement(self,eid: str,refinement: Refinement)->None:
        with self._connect() as db:
            row=db.execute("SELECT state FROM executions WHERE id=?",(eid,)).fetchone()
            if row is None: raise KeyError(eid)
            if row["state"]!=WorkflowState.DISCOVERED.value: raise ValueError("Refinement can only be saved for a discovered execution")
            db.execute("INSERT INTO refinements(execution_id,payload) VALUES(?,?)",(eid,refinement.model_dump_json()))
            db.execute("UPDATE executions SET state=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",(WorkflowState.AWAITING_REFINEMENT_APPROVAL.value,eid))
            db.execute("INSERT INTO events(execution_id,event,detail) VALUES(?,?,?)",(eid,"refinement_created",refinement.issue_key))
    def get_refinement(self,eid: str)->Refinement:
        with self._connect() as db: row=db.execute("SELECT payload FROM refinements WHERE execution_id=?",(eid,)).fetchone()
        if row is None: raise KeyError(eid)
        return Refinement.model_validate_json(row["payload"])
    def approve_refinement(self,eid: str,*,approved_by: str,approved: bool,comment: str="")->WorkflowState:
        with self._connect() as db:
            row=db.execute("SELECT state FROM executions WHERE id=?",(eid,)).fetchone()
            if row is None: raise KeyError(eid)
            if row["state"]!=WorkflowState.AWAITING_REFINEMENT_APPROVAL.value: raise ValueError("Refinement approval is only valid while awaiting approval")
            target=WorkflowState.IMPLEMENTING if approved else WorkflowState.REJECTED
            db.execute("INSERT INTO approvals(execution_id,gate,approved_by,approved,comment) VALUES(?,?,?,?,?)",(eid,"refinement",approved_by,int(approved),comment))
            db.execute("UPDATE executions SET state=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",(target.value,eid))
            db.execute("INSERT INTO events(execution_id,event,detail) VALUES(?,?,?)",(eid,"refinement_approved" if approved else "refinement_rejected",approved_by))
        return target
    def transition(self,eid: str,target: WorkflowState)->None:
        allowed={WorkflowState.IMPLEMENTING:{WorkflowState.VALIDATING,WorkflowState.BLOCKED,WorkflowState.FAILED},WorkflowState.VALIDATING:{WorkflowState.AWAITING_FINAL_APPROVAL,WorkflowState.BLOCKED,WorkflowState.FAILED},WorkflowState.AWAITING_FINAL_APPROVAL:{WorkflowState.READY_TO_PUSH,WorkflowState.REJECTED}}
        with self._connect() as db:
            row=db.execute("SELECT state FROM executions WHERE id=?",(eid,)).fetchone()
            if row is None: raise KeyError(eid)
            source=WorkflowState(row["state"])
            if target not in allowed.get(source,set()): raise ValueError(f"Transition {source.value} -> {target.value} is not allowed")
            if target==WorkflowState.READY_TO_PUSH and not db.execute("SELECT 1 FROM approvals WHERE execution_id=? AND gate='final' AND approved=1",(eid,)).fetchone(): raise ValueError("Final human approval is required before READY_TO_PUSH")
            db.execute("UPDATE executions SET state=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",(target.value,eid))
            db.execute("INSERT INTO events(execution_id,event,detail) VALUES(?,?,?)",(eid,"state_transition",f"{source.value}->{target.value}"))
