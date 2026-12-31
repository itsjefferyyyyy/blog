"""Calls the FastAPI backend."""

import httpx

from .errors import BlogError


class Api:
    def __init__(self, server: str, token: str = "", transport: httpx.BaseTransport | None = None):
        self.server = server
        self.http = httpx.Client(
            base_url=server + "/api",
            headers={"Authorization": f"Bearer {token}"} if token else {},
            timeout=60,  # a sleeping database needs a moment to wake up
            transport=transport,
        )

    def call(self, method: str, path: str, **options):
        try:
            response = self.http.request(method, path, **options)
        except httpx.HTTPError as error:
            raise BlogError(f"{self.server} cannot be reached: {error}") from error
        if response.status_code == 401 and path != "/auth/login":
            raise BlogError('Your login has expired. Run "blog login".')
        if not response.is_success:
            raise BlogError(self.detail(response))
        if response.status_code == 204:
            return None
        try:
            return response.json()
        except ValueError as error:
            raise BlogError(f"{self.server} is not the backend of the blog.") from error

    @staticmethod
    def detail(response: httpx.Response) -> str:
        try:
            detail = response.json()["detail"]
        except (ValueError, KeyError, TypeError):
            return f"The server answered with error {response.status_code}."
        if isinstance(detail, list):
            return ", ".join(f"{item['loc'][-1]}: {item['msg']}" for item in detail)
        return str(detail)

    def login(self, email: str, password: str) -> str:
        data = {"email": email, "password": password}
        return self.call("POST", "/auth/login", json=data)["access_token"]

    def logout(self) -> None:
        self.call("POST", "/auth/logout")

    def articles(self) -> dict[str, dict]:
        return {item["slug"]: item for item in self.call("GET", "/admin/articles")}

    def article(self, article_id: int) -> dict:
        return self.call("GET", f"/admin/articles/{article_id}")

    def save(self, article_id: int | None, data: dict) -> dict:
        if article_id is None:
            return self.call("POST", "/admin/articles", json=data)
        return self.call("PUT", f"/admin/articles/{article_id}", json=data)

    def upload(self, data: bytes, content_type: str) -> str:
        headers = {"Content-Type": content_type}
        return self.call("POST", "/admin/images", content=data, headers=headers)["url"]

    def refresh(self, site: str) -> str | None:
        """Tell the website that articles changed. Return the problem, if there is one."""
        try:
            response = self.http.post(f"{site}/revalidate")
        except httpx.HTTPError as error:
            return str(error)
        return None if response.status_code == 204 else f"error {response.status_code}"
