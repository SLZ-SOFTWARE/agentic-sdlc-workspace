import pytest
from agentic_sdlc.jira import JiraError,JiraRestClient
def test_jira_requires_credentials():
    with pytest.raises(JiraError): JiraRestClient(base_url="",email="",token="")
