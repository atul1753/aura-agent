"""API tools for AURA agent system."""

import requests
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod


class APIResult:
    """Result of an API call."""

    def __init__(self, success: bool, data: Any = None, status_code: Optional[int] = None, error: str = ""):
        self.success = success
        self.data = data
        self.status_code = status_code
        self.error = error


class APITool(ABC):
    """Abstract base class for API tools."""

    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    @abstractmethod
    def call_endpoint(self, endpoint: str, method: str = "GET",
                     params: Optional[Dict[str, Any]] = None,
                     data: Optional[Dict[str, Any]] = None) -> APIResult:
        """Call a specific API endpoint."""
        pass

    def _make_request(self, url: str, method: str = "GET",
                     params: Optional[Dict[str, Any]] = None,
                     data: Optional[Dict[str, Any]] = None,
                     json_data: Optional[Dict[str, Any]] = None) -> APIResult:
        """Make HTTP request."""
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json_data,
                timeout=30
            )

            if response.status_code >= 200 and response.status_code < 300:
                try:
                    return APIResult(success=True, data=response.json(), status_code=response.status_code)
                except ValueError:
                    return APIResult(success=True, data=response.text, status_code=response.status_code)
            else:
                return APIResult(
                    success=False,
                    error=f"HTTP {response.status_code}: {response.text}",
                    status_code=response.status_code
                )

        except requests.RequestException as e:
            return APIResult(success=False, error=str(e))


class RESTAPITool(APITool):
    """Generic REST API tool."""

    def call_endpoint(self, endpoint: str, method: str = "GET",
                     params: Optional[Dict[str, Any]] = None,
                     data: Optional[Dict[str, Any]] = None) -> APIResult:
        """Call REST API endpoint."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return self._make_request(url, method, params, data)


class ExampleAPITool(RESTAPITool):
    """Example API tool for demonstration."""

    def __init__(self):
        super().__init__(base_url="https://jsonplaceholder.typicode.com")

    def get_posts(self, user_id: Optional[int] = None) -> APIResult:
        """Get posts, optionally filtered by user ID."""
        params = {"userId": user_id} if user_id else None
        return self.call_endpoint("posts", params=params)

    def create_post(self, title: str, body: str, user_id: int) -> APIResult:
        """Create a new post."""
        data = {"title": title, "body": body, "userId": user_id}
        return self.call_endpoint("posts", method="POST", json_data=data)