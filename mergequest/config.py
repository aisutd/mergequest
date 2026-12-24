"""Runtime configuration, read from environment variables.

Secrets such as the GitHub token are never written in the source code.
They come from the environment, so each developer supplies their own and
nothing sensitive is committed to Git.
"""

import os

GITHUB_TOKEN_VAR = "GITHUB_TOKEN"


def get_github_token(environ=None):
    """Return the GitHub token, or None when no usable token is set.

    MergeQuest works without a token (GitHub allows anonymous requests at
    a lower rate limit), so a missing token is not an error.

    `environ` defaults to the real process environment. Tests pass a plain
    dict instead, so they never depend on the machine they run on.
    """
    if environ is None:
        environ = os.environ
    token = environ.get(GITHUB_TOKEN_VAR, "").strip()
    return token or None


def load_env_file(path=".env", environ=None):
    """Copy settings from a .env file into the environment, if the file exists.

    Each useful line looks like NAME=value. Blank lines and lines starting
    with "#" are ignored. A setting that is already in the environment is
    left alone, so a value you set in the terminal always wins.

    Returns True if the file was found and read, False otherwise.
    """
    if environ is None:
        environ = os.environ
    try:
        with open(path, encoding="utf-8") as file:
            lines = file.read().splitlines()
    except OSError:
        return False

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip().strip("'\"")
        if name and name not in environ:
            environ[name] = value
    return True
