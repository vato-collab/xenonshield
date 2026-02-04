from pydantic import BaseModel


class TenantOut(BaseModel):
    tenant_id: str
    name: str

    class Config:
        from_attributes = True
