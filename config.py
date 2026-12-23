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
