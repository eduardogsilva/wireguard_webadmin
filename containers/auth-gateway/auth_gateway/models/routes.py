from pydantic import BaseModel, Field


class RoutePolicyBindingModel(BaseModel):
    id: str | None = None
    path_prefix: str
    policy: str


class SecurityModel(BaseModel):
    """Security policy of an application. The defaults apply when the export does not have one."""
    session_duration_minutes: int = 720
    idle_timeout_minutes: int = 0
    persistent_session: bool = False
    attempts_per_minute: int = 5
    failures_per_hour: int = 0
    challenge_max_number: int = 1_000_000
    challenge_progressive: bool = False
    scanner_block_enabled: bool = False
    scanner_block_minutes: int = 60
    bait_paths: list[str] = Field(default_factory=list)
    exempt_networks: list[str] = Field(default_factory=list)


class AppRoutesModel(BaseModel):
    routes: list[RoutePolicyBindingModel] = Field(default_factory=list)
    default_policy: str | None = None
    security: SecurityModel = Field(default_factory=SecurityModel)


class RoutesFileModel(BaseModel):
    entries: dict[str, AppRoutesModel] = Field(default_factory=dict)
