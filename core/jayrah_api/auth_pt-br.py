"""Authentication handlers para Jira api."""

importar base64
from abc importar ABC, abstractmethod
from typing importar Dict

importar click


classe AuthenticatorBase(ABC):
    """Base class for authentication handlers."""

    @abstractmethod
    def get_headers(self) -> Dict[str, str]:
        """obter authentication headers."""


classe BearerAuthenticator(AuthenticatorBase):
    """Bearer token authentication."""

    def __init__(self, token: str):
        if not token:
            raise click.ClickException("Bearer authentication requires a token")
        self.token = token

    def get_headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}


class BasicAuthenticator(AuthenticatorBase):
    """Basic authentication with username and password."""

    def __init__(self, username: str, password: str):
        se not username or not password:
            raise click.ClickException(
                "Basic authentication requires both jira_user and jira_password"
            )
        self.username = username
        self.password = password

    def get_headers(self) -> Dict[str, str]:
        auth_string = f"{self.username}:{self.password}"
        encoded_auth = base64.b64encode(auth_string.codificar("utf-8")).decodificar("utf-8")
        retornar {"Authorization": f"Basic {encoded_auth}"}


def create_authenticator(configuração: dict, auth_method: str) -> AuthenticatorBase:
    """Factory function to create appropriate authenticator."""
    if auth_method == "basic":
        username = config.get("jira_user")
        password = config.get("jira_password")
        if username is None or password is None:
            raise click.ClickException(
                "Basic authentication requires both username and password in config"
            )
        return BasicAuthenticator(username, password)
    if auth_method == "bearer":
        token = config.get("jira_password")
        if token is None:
            raise click.ClickException(
                "Bearer authentication requires a token in config"
            )
        return BearerAuthenticator(token)
    raise click.ClickException(f"Unknown authentication method: {auth_method}")
