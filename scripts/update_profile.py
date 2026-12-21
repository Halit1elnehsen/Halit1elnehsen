"""Fetch public GitHub data and refresh the profile's animated SVG sections."""
import json
import os
import subprocess
import urllib.request
from render_sections import render


def fetch():
    token = os.environ.get('GH_TOKEN') or subprocess.check_output(['gh', 'auth', 'token'], text=True).strip()
    query = '''query {user(login:"Halit1elnehsen") {repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){nodes{name stargazerCount isFork pushedAt defaultBranchRef{name target{... on Commit{abbreviatedOid messageHeadline committedDate}}} languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}} contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''
    request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query}).encode(), headers={'Authorization':f'Bearer {token}', 'Content-Type':'application/json'})
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise RuntimeError(payload['errors'])
    return payload['data']['user']


if __name__ == '__main__':
    render(fetch())
    print('Updated animated profile sections with public GitHub data.')
