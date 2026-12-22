
from pathlib import Path

WORKSPACE = (Path(__file__).parent / "workspace").resolve()

ALLOWED_EXTENSIONS = {
    ".py", ".js", ".html", ".css",
    ".md", ".txt", ".json", ".sql"
}

MAX_FILE_SIZE = 100_000


def safe_path(filename):
    path = (WORKSPACE / filename).resolve()

    if not path.is_relative_to(WORKSPACE):
        raise ValueError("Access outside workspace is denied")

    if any(part.startswith(".") for part in
           path.relative_to(WORKSPACE).parts):
        raise ValueError("Hidden files are not allowed")

    return path


def list_project_files():
    files = []

    for path in WORKSPACE.rglob("*"):
        try:
            relative = path.relative_to(WORKSPACE)
            safe_path(str(relative))

            if (
                path.is_file()
                and path.suffix.lower() in ALLOWED_EXTENSIONS
            ):
                files.append(str(relative))

        except (ValueError, OSError):
            continue

        if len(files) >= 100:
            break

    return {
        "files": files,
        "total": len(files)
    }


def read_project_file(filename):
    try:
        path = safe_path(filename)

        if not path.is_file():
            return {"error": "File not found"}

        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return {"error": "File type not allowed"}

        if path.stat().st_size > MAX_FILE_SIZE:
            return {"error": "File is too large"}

        return {
            "filename": filename,
            "content": path.read_text(encoding="utf-8")
        }

    except (ValueError, OSError) as e:
        return {"error": str(e)}


def search_project_files(keyword):
    if not keyword.strip():
        return {"error": "Keyword cannot be empty"}

    results = []

    for filename in list_project_files()["files"]:
        data = read_project_file(filename)

        if "error" in data:
            continue

        for number, line in enumerate(
            data["content"].splitlines(), start=1
        ):
            if keyword.lower() in line.lower():
                results.append({
                    "file": filename,
                    "line": number,
                    "content": line
                })

                if len(results) >= 50:
                    return {
                        "keyword": keyword,
                        "matches": results
                    }

    return {
        "keyword": keyword,
        "matches": results
    }
