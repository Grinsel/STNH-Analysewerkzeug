"""
Wo dieses Werkzeug bei GitHub liegt. Der Name steht im Code nur hier, tests/test_ourrepo.py passt darauf auf. In den Anleitungen (anleitung/*.md) steht er in den Verweisen.

Heißt das Repo einmal anders: hier und in den Anleitungen ändern, am selben Tag umbenennen. GitHub leitet das meiste weiter, die Webseite aber nicht.
"""
OWNER, REPO = "Spock55000", "STNH-ARGUS"
NAME = f"{OWNER}/{REPO}"
HOME = f"https://github.com/{NAME}"
API = f"https://api.github.com/repos/{NAME}"
RAW = f"https://raw.githubusercontent.com/{NAME}"
PAGES = f"https://{OWNER.lower()}.github.io"     # Webseiten aller Repos, auch des Berichte-Repos
SITE = f"{PAGES}/{REPO}/"
