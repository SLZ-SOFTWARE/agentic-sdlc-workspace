"""CLI for diagnosis, Jira discovery, refinement, and human approval."""
from __future__ import annotations
import argparse, asyncio, json, os, sys
from pathlib import Path
import yaml
from dotenv import load_dotenv
from .context import resolve_workspace,resolve_path
from .jira import JiraRestClient,JiraError
from .providers import OpenAICompatibleProvider,ProviderError
from .agents import RefinementAgent
from .store import StateStore

def settings():
    load_dotenv(); workspace=resolve_workspace(os.getenv("ASDLC_CONFIG")); cfgpath=resolve_path(os.getenv("ASDLC_CONFIG","config/default.yaml"),workspace=workspace); config=yaml.safe_load(cfgpath.read_text(encoding="utf-8")) if cfgpath.exists() else {}; db=resolve_path(os.getenv("ASDLC_DATABASE",config.get("database","runtime/agentic-sdlc.sqlite3")),workspace=workspace); return workspace,config,StateStore(db)
def main()->int:
    parser=argparse.ArgumentParser(prog="asdlc"); subs=parser.add_subparsers(dest="command",required=True); subs.add_parser("doctor"); subs.add_parser("jira-list"); ref=subs.add_parser("refine"); ref.add_argument("issue_key"); approve=subs.add_parser("approve-refinement"); approve.add_argument("execution_id"); approve.add_argument("--by",required=True); approve.add_argument("--reject",action="store_true"); approve.add_argument("--comment",default=""); args=parser.parse_args()
    try:
        workspace,config,store=settings()
        if args.command=="doctor":
            print(json.dumps({"workspace":str(workspace),"config_found":(workspace/"config/default.yaml").exists(),"python":sys.version.split()[0],"jira_configured":bool(os.getenv("JIRA_BASE_URL") and os.getenv("JIRA_EMAIL") and os.getenv("JIRA_API_TOKEN")),"ai_configured":bool(os.getenv("ASDLC_AI_API_KEY") and os.getenv("ASDLC_AI_MODEL")),"database":str(store.path)},indent=2)); return 0
        if args.command=="jira-list": print(json.dumps(asyncio.run(JiraRestClient().search_assigned(os.getenv("JIRA_PROJECT_KEY"))),indent=2)); return 0
        if args.command=="refine":
            issue=asyncio.run(JiraRestClient().get_issue(args.issue_key)); eid=store.create(args.issue_key); refinement=asyncio.run(RefinementAgent(OpenAICompatibleProvider()).refine(issue)); store.save_refinement(eid,refinement); print(json.dumps({"execution_id":eid,"state":store.get_state(eid).value,"refinement":refinement.model_dump()},indent=2)); return 0
        if args.command=="approve-refinement":
            state=store.approve_refinement(args.execution_id,approved_by=args.by,approved=not args.reject,comment=args.comment); print(json.dumps({"execution_id":args.execution_id,"state":state.value},indent=2)); return 0
    except (JiraError,ProviderError,ValueError,KeyError,OSError) as exc: print(f"error: {exc}",file=sys.stderr); return 2
    return 1
if __name__=="__main__": raise SystemExit(main())
