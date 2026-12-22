
from mcp.server.fastmcp import FastMCP
import github_tools as github
import file_tools as files
import database_tools as db

mcp = FastMCP("ContextForge")


# General tools

@mcp.tool()
def server_status() -> dict:
    """Check the current status of ContextForge."""
    return {
        "server": "ContextForge",
        "status": "online",
        "version": "1.0.0"
    }


@mcp.tool()
def get_project_info() -> dict:
    """Get information about ContextForge."""
    return {
        "name": "ContextForge",
        "type": "MCP-Powered AI Developer Agent",
        "language": "Python",
        "purpose": "Connect AI with developer tools"
    }


# GitHub tools

@mcp.tool()
def github_profile(username: str) -> dict:
    """Retrieve a public GitHub user profile."""
    return github.get_user_profile(username)


@mcp.tool()
def github_repositories(username: str) -> dict:
    """List up to 20 public GitHub repositories."""
    result = github.get_repositories(username)
    return result if isinstance(result, dict) else {
        "repositories": result
    }


@mcp.tool()
def github_repository_details(owner: str, repo: str) -> dict:
    """Retrieve detailed repository information."""
    return github.get_repository_details(owner, repo)


@mcp.tool()
def github_issues(owner: str, repo: str) -> dict:
    """Retrieve open GitHub issues."""
    result = github.get_repository_issues(owner, repo)
    return result if isinstance(result, dict) else {
        "issues": result
    }


@mcp.tool()
def github_commits(owner: str, repo: str) -> dict:
    """Retrieve five recent repository commits."""
    result = github.get_recent_commits(owner, repo)
    return result if isinstance(result, dict) else {
        "commits": result
    }


# Local file tools

@mcp.tool()
def list_project_files() -> dict:
    """List permitted files in the local workspace."""
    return files.list_project_files()


@mcp.tool()
def read_project_file(filename: str) -> dict:
    """Read a permitted file from the workspace."""
    return files.read_project_file(filename)


@mcp.tool()
def search_project_files(keyword: str) -> dict:
    """Search workspace files for a keyword."""
    return files.search_project_files(keyword)


# Database tools

@mcp.tool()
def database_tables() -> dict:
    """List available database tables."""
    return db.list_tables()


@mcp.tool()
def database_schema(table_name: str) -> dict:
    """Get the column structure of a database table."""
    return db.describe_table(table_name)


@mcp.tool()
def database_records(table_name: str) -> dict:
    """Retrieve records from an allowed database table."""
    return db.get_table_data(table_name)


@mcp.tool()
def database_task_summary() -> dict:
    """Get counts of completed, pending and ongoing tasks."""
    return db.get_task_summary()


@mcp.tool()
def database_developer_tasks(developer_name: str) -> dict:
    """Retrieve tasks assigned to a particular developer."""
    return db.get_developer_tasks(developer_name)


if __name__ == "__main__":
    mcp.run(transport="stdio")
