# person_mcp_v2.py
import os
import json
import uuid
import datetime
from typing import Annotated, Optional, Any

from pydantic import BaseModel, Field, EmailStr, field_validator

from mcp.server.fastmcp import FastMCP

# ---------------------------
# Pydantic v2 models (complex)
# ---------------------------

class Address(BaseModel):
    line1: str
    line2: Optional[str] = None
    city: str
    state: Optional[str] = None
    country: str = "India"
    postal_code: Optional[str] = None
    is_primary: bool = False

class Employment(BaseModel):
    company: str
    role: str
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    responsibilities: list[str] = Field(default_factory=list)

class ContactInfo(BaseModel):
    primary_phone: Optional[str] = None
    other_phones: list[str] = Field(default_factory=list)
    email: Optional[EmailStr] = None
    preferred_contact_method: str = Field(default="email", pattern=r"^(email|phone|sms)$")

class Person(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    first_name: str
    last_name: Optional[str] = None

    # Pydantic v2 preferred pattern for constrained primitives
    age: Optional[Annotated[int, Field(ge=0, le=120)]] = None

    email: Optional[EmailStr] = None
    addresses: list[Address] = Field(default_factory=list)
    contact: Optional[ContactInfo] = None
    skills: list[str] = Field(default_factory=list)
    previous_employers: list[Employment] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.utcnow())

    @field_validator("skills", mode="before")
    @classmethod
    def normalize_skills(cls, v):
        # accept None, comma-separated string, or list; produce deduped, stripped list
        if v is None:
            return []
        if isinstance(v, str):
            parts = [s.strip() for s in v.split(",") if s.strip()]
            # preserve order + dedupe
            return list(dict.fromkeys(parts))
        if isinstance(v, list):
            return list(dict.fromkeys([str(s).strip() for s in v if s]))
        return v

    def to_record(self) -> dict:
        """
        Convert to JSON-serializable dict:
        - uuid -> str
        - datetimes/dates -> isoformat
        - nested models already become dicts via model_dump()
        """
        d = self.model_dump()  # pydantic v2
        d["id"] = str(d["id"])
        if isinstance(d.get("created_at"), (datetime.datetime,)):
            d["created_at"] = d["created_at"].isoformat()

        # normalize nested employment dates
        for emp in d.get("previous_employers", []):
            for k in ("start_date", "end_date"):
                if emp.get(k) and isinstance(emp[k], (datetime.date, datetime.datetime)):
                    emp[k] = emp[k].isoformat()

        return d

# ---------------------------
# MCP server + tools
# ---------------------------

mcp = FastMCP("person_db_demo_v2")

@mcp.tool()
def add_person(person: dict, db_path: str = "people_db.jsonl") -> dict:
    """
    Validate/construct a Person from incoming JSON (dict), append as a JSON line
    to db_path, and return an acknowledgement with the created id and path.
    """
    try:
        p = Person(**person)
    except Exception as e:
        return {"ok": False, "error": "validation_error", "detail": str(e)}

    # Ensure directory exists
    os.makedirs(os.path.dirname(os.path.abspath(db_path)) or ".", exist_ok=True)

    record = p.to_record()

    try:
        # Simple append. For multi-process safety, replace with portalocker or another lock.
        with open(db_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception as e:
        return {"ok": False, "error": "io_error", "detail": str(e)}

    return {"ok": True, "id": record["id"], "path": os.path.abspath(db_path)}

@mcp.tool()
def tail_people(limit: int = 10, db_path: str = "people_db.jsonl") -> dict:
    """
    Return the last `limit` people from the JSONL file (useful for quick checks).
    """
    if not os.path.exists(db_path):
        return {"ok": True, "items": []}
    items: list[dict] = []
    try:
        with open(db_path, "r", encoding="utf-8") as fh:
            lines = fh.read().splitlines()
            for ln in lines[-limit:]:
                if not ln.strip():
                    continue
                items.append(json.loads(ln))
    except Exception as e:
        return {"ok": False, "error": "io_error", "detail": str(e)}
    return {"ok": True, "items": items}

if __name__ == "__main__":
    mcp.run()
