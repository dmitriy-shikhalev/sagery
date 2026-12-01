from enum import StrEnum


class JobStatus(StrEnum):
    PREPARING = "preparing"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    ABORTED = "aborted"


class OperatorStatus(StrEnum):
    NOT_STARTED = "not_started"
    RUNNING = "running"
    ERROR = "error"
    DONE = "done"
    ABORTED = "aborted"
