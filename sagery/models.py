from pydantic import BaseModel

from sagery.enums import Status


class Job(BaseModel):
    id: str
    saga_name: str
    comment: str | None
    status: Status
