import httpx


class ApiError(Exception):
    def __init__(self, status, code, message):
        self.status = status
        self.code = code
        super().__init__(f"{status} {code}: {message}")


class ApiClient:
    def __init__(self, base_url, timeout=5, api_key=None):
        self.headers = {"X-API-Key": api_key} if api_key else {}
        self.url = base_url.rstrip("/") + "/api/v1/tasks"
        self.timeout = timeout

    def _request(self, method, path="", **kwargs):
        try:
            response = httpx.request(
                method, self.url + path, headers=self.headers, timeout=self.timeout, **kwargs
            )
        except httpx.RequestError:
            raise ConnectionError("Нет соединения с сервером.") from None

        if response.is_error:
            error = response.json()["error"]
            raise ApiError(response.status_code, error["code"], error["message"])
        return response.json()

    def create_task(self, description):
        return self._request("POST", json={"description": description})

    def get_task(self, task_id):
        return self._request("GET", f"/{task_id}")

    def edit_task(self, task_id, description):
        return self._request("PATCH", f"/{task_id}", json={"description": description})
