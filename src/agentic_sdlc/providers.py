"""OpenAI-compatible provider over HTTP; alternative providers implement AIProvider."""
from __future__ import annotations
import json, os, re
import httpx
from pydantic import BaseModel

class ProviderError(RuntimeError): pass
_SECRET=re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+|api[_-]?key\s*[:=]\s*)[^\s,;]+")
def redact(value: str)->str: return _SECRET.sub(r"\1[REDACTED]",value)
class OpenAICompatibleProvider:
    name="openai-compatible"
    def __init__(self,*,api_key: str|None=None,base_url: str|None=None,model: str|None=None):
        self.api_key=api_key or os.getenv("ASDLC_AI_API_KEY",""); self.base_url=(base_url or os.getenv("ASDLC_AI_BASE_URL","https://api.openai.com/v1")).rstrip("/"); self.model=model or os.getenv("ASDLC_AI_MODEL","")
        if not self.api_key or not self.model: raise ProviderError("ASDLC_AI_API_KEY and ASDLC_AI_MODEL are required")
    async def generate(self,*,system: str,user: str,output_model: type[BaseModel])->BaseModel:
        payload={"model":self.model,"messages":[{"role":"system","content":system},{"role":"user","content":user}],"response_format":{"type":"json_object"}}
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                response=await client.post(self.base_url+"/chat/completions",headers={"Authorization":f"Bearer {self.api_key}"},json=payload); response.raise_for_status()
                content=response.json()["choices"][0]["message"]["content"]; return output_model.model_validate(json.loads(content))
        except (httpx.HTTPError,KeyError,ValueError) as exc: raise ProviderError(redact(f"Provider request failed: {exc}")) from exc
