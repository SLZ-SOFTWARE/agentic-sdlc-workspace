import pytest
from pydantic import ValidationError
from agentic_sdlc.models import Refinement
def test_refinement_rejects_unknown_fields():
    with pytest.raises(ValidationError): Refinement.model_validate({"issue_key":"A-1","unexpected":True})
