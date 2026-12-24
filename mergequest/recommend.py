"""Decides which repositories to recommend for a set of keywords.

This is the "brain" between the user's input and the GitHub client. Right
now it only chooses how to search; scoring and ranking will be added here.
"""


def recommend_repositories(client, keywords, language=None, count=5):
    """Return up to `count` repositories for the keywords, best matches first.

    Step 1: ask for repositories that match ALL the keywords. These are the
            most relevant, but with three keywords there are often very few.
    Step 2: if that did not fill the list, ask for repositories that match
            ANY keyword and use them to fill the remaining places.

    `client` is a GitHubClient (or anything with the same
    search_repositories method, which is how the tests supply a fake).
    """
    results = client.search_repositories(
        keywords, language=language, max_results=count, match_all=True
    )

    more_than_one_keyword = len([k for k in keywords if k and k.strip()]) > 1
    if len(results) < count and more_than_one_keyword:
        # Ask for extra, because some will be repositories we already have.
        broader = client.search_repositories(
            keywords,
            language=language,
            max_results=count + len(results),
            match_all=False,
        )
        seen = {repo.get("full_name") for repo in results}
        for repo in broader:
            if len(results) >= count:
                break
            if repo.get("full_name") not in seen:
                seen.add(repo.get("full_name"))
                results.append(repo)

    return results
