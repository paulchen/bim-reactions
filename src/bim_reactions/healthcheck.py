import os
from http.client import HTTPConnection


def main():
    host = os.environ["BIND_ADDRESS"].strip().strip("[]")
    host = {"0.0.0.0": "127.0.0.1", "::": "::1"}.get(host, host)
    port = int(os.environ["PORT"])
    probes = (
        ("/text", b'{"username":"healthcheck","text":""}'),
        ("/image?keyword=bimride", b"{}"),
    )
    healthy = True
    for path, body in probes:
        connection = HTTPConnection(host, port, timeout=3)
        try:
            connection.request(
                "POST", path, body=body, headers={"Content-Type": "application/json"}
            )
            with connection.getresponse() as response:
                if response.status != 200:
                    healthy = False
        finally:
            connection.close()
    return 0 if healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
