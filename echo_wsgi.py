from urllib.parse import parse_qsl


def application(environ, start_response):
    query = environ.get("QUERY_STRING", "")
    form = ""
    content_type = environ.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower()
    if environ["REQUEST_METHOD"] == "POST" and content_type == "application/x-www-form-urlencoded":
        length = int(environ.get("CONTENT_LENGTH") or 0)
        form = environ["wsgi.input"].read(length).decode("utf-8", errors="replace")

    lines = []
    for method, parameters in (("GET", query), ("POST", form)):
        lines.append(f"{method}:")
        for name, value in parse_qsl(parameters, keep_blank_values=True):
            lines.append(f"{name}={value}")

    body = ("\n".join(lines) + "\n").encode("utf-8")
    start_response("200 OK", [
        ("Content-Type", "text/plain; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ])
    return [body]
