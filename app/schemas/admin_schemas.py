from typing import Literal
from pydantic import BaseModel

class AdminApprovalRequest(BaseModel):
    approval_status: Literal["approved", "rejected"]
