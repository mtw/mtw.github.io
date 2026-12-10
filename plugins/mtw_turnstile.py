"""Turnstile widget on every form that posts to the form handler.

The handler refuses a post without a valid token once its secret is set. Each form id maps
to the action its widget is rendered with, mirroring `turnstile:` in src/forms.js of the
handler, which checks that a token was issued for exactly that form.

Runs on each written page rather than on page content, because the guide feedback box comes
from a template and never passes through the content pipeline. scripts/optimize_publish.py
minifies afterwards. With TURNSTILE_SITEKEY empty the pages are left exactly as they were,
so the site builds and deploys unchanged until a widget exists.
"""
import re

from pelican import signals

SCRIPT = ('<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" '
          'async defer></script>')
ACTIONS = {
    'mtw-contact': 'contact',
    'mtw-supervision': 'supervision',
    'mtw-guide-feedback': 'feedback',
}
FORM = re.compile(
    r'<form\b[^>]*action="https://forms\.rnaforecast\.com/(?P<id>[\w-]+)"[^>]*>.*?</form>', re.S)
SUBMIT = re.compile(r'<button\b[^>]*type="submit"', re.S)


def protect_forms(html, sitekey):
    """Insert a widget before each handler form's submit button and the script once.
    Returns the page and the number of widgets added."""
    if not sitekey:
        return html, 0
    count = 0

    def widget(match):
        nonlocal count
        action = ACTIONS.get(match.group('id'))
        form = match.group(0)
        if action is None or 'cf-turnstile' in form:
            return form
        count += 1
        box = (f'<div class="cf-turnstile" data-sitekey="{sitekey}" '
               f'data-action="{action}" data-size="flexible"></div>\n'
               '<noscript><p class="form-note">This form needs JavaScript for its spam '
               'check. Without it, please write by e-mail instead.</p></noscript>\n')
        submit = SUBMIT.search(form)
        at = submit.start() if submit else form.rindex('</form>')
        return form[:at] + box + form[at:]

    html = FORM.sub(widget, html)
    if count:
        first = html.index('<div class="cf-turnstile"')
        html = html[:first] + SCRIPT + '\n' + html[first:]
    return html, count


def written(path, context):
    if not str(path).endswith('.html'):
        return
    with open(path, encoding='utf-8') as f:
        html = f.read()
    out, count = protect_forms(html, context.get('TURNSTILE_SITEKEY'))
    if count:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)


def register():
    signals.content_written.connect(written)
