from typing import Annotated, Literal

from pydantic import BaseModel, Field


class IPRuleModel(BaseModel):
    address: str
    prefix_length: int | None = None
    action: Literal["allow", "deny"]
    description: str | None = ""


class TotpMethodModel(BaseModel):
    type: Literal["totp"]
    totp_secret: str | None = None


class LocalPasswordMethodModel(BaseModel):
    type: Literal["local_password"]


class EmailMethodModel(BaseModel):
    """Method that verifies the email of the user and only accepts the addresses and domains of its lists."""
    allowed_domains: list[str] = Field(default_factory=list)
    allowed_emails: list[str] = Field(default_factory=list)


class OIDCMethodModel(EmailMethodModel):
    type: Literal["oidc"]
    provider: str
    client_id: str
    client_secret: str
    allow_any_account: bool = False


class EmailCodeMethodModel(EmailMethodModel):
    type: Literal["email_code"]


class IPAddressMethodModel(BaseModel):
    type: Literal["ip_address"]
    rules: list[IPRuleModel] = Field(default_factory=list)


AuthMethodModel = Annotated[
    TotpMethodModel | LocalPasswordMethodModel | OIDCMethodModel | EmailCodeMethodModel | IPAddressMethodModel,
    Field(discriminator="type"),
]


class UserModel(BaseModel):
    email: str | None = ""
    password_hash: str | None = None
    totp_secret: str | None = ""


class GroupModel(BaseModel):
    users: list[str] = Field(default_factory=list)


class PolicyModel(BaseModel):
    policy_type: Literal["bypass", "deny", "protected", "error"]
    groups: list[str] = Field(default_factory=list)
    methods: list[str] = Field(default_factory=list)
    error_message: str | None = None


class EmailSettingsModel(BaseModel):
    """SMTP account used to send the login codes."""
    host: str
    port: int
    encryption: Literal["ssl", "tls", "none", "noauth"] = "tls"
    username: str = ""
    password: str = Field(default="", repr=False)
    from_address: str


class AuthPoliciesFileModel(BaseModel):
    email_settings: EmailSettingsModel | None = None
    auth_methods: dict[str, AuthMethodModel] = Field(default_factory=dict)
    groups: dict[str, GroupModel] = Field(default_factory=dict)
    users: dict[str, UserModel] = Field(default_factory=dict)
    policies: dict[str, PolicyModel] = Field(default_factory=dict)
