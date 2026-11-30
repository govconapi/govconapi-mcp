"""GovCon API MCP server, federal contract data for AI assistants."""
from importlib.metadata import PackageNotFoundError, version

# The version's one home is pyproject.toml; read it from the installed metadata. A hardcoded
# string here said 0.1.0 through the 0.3.1 release. `unknown` only in a never-installed source tree.
try:
    __version__ = version("govconapi-mcp")
except PackageNotFoundError:  # source checkout (the hosted connector imports it this way): read pyproject.toml
    import re
    from pathlib import Path
    try:
        _toml = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text()
        __version__ = re.search(r'^version\s*=\s*"([^"]+)"', _toml, re.M).group(1)
    except (OSError, AttributeError):
        __version__ = "unknown"
