"""Jira Cloud REST adapter using user-supplied credentials."""
from __future__ import annotations
import os
import httpx
class JiraError(RuntimeError): pass
class JiraRestClient:
    def __init__(self,base_url: str|None=None,email: str|None=None,token: str|None=None):
        self.base_url=(base_url or os.getenv("JIRA_BASE_URL","")).rstrip("/"); self.email=email or os.getenv("JIRA_EMAIL",""); self.token=token or os.getenv("JIRA_API_TOKEN","")
        if not all((self.base_url,self.email,self.token)): raise JiraError("JIRA_BASE_URL, JIRA_EMAIL, and JIRA_API_TOKEN are required")
    async def get_issue(self,issue_key: str)->dict:
        async with httpx.AsyncClient(base_url=self.base_url,auth=(self.email,self.token),timeout=30) as client:
            response=await client.get(f"/rest/api/3/issue/{issue_key}",params={"fields":"summary,description,issuetype,labels,priority,assignee"})
            if response.is_error: raise JiraError(f"Jira returned HTTP {response.status_code}")
            return response.json()
    async def search_assigned(self,project_key: str|None=None)->list[dict]:
        jql="assignee = currentUser() AND resolution is EMPTY"
        if project_key: jql+=f" AND project = {project_key}"
        async with httpx.AsyncClient(base_url=self.base_url,auth=(self.email,self.token),timeout=30) as client:
            response=await client.get("/rest/api/3/search",params={"jql":jql,"maxResults":50,"fields":"summary,status,issuetype"})
            if response.is_error: raise JiraError(f"Jira returned HTTP {response.status_code}")
            return response.json().get("issues",[])
