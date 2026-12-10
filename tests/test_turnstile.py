"""Turnstile: every form posting to the form handler can be given a widget with the action
the handler expects, and a build without a sitekey is unchanged."""

import importlib.util
import re
from pathlib import Path

import pytest

from tests.site_test_utils import build_site

spec = importlib.util.spec_from_file_location(
    'mtw_turnstile', Path(__file__).resolve().parents[1] / 'plugins' / 'mtw_turnstile.py')
turnstile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(turnstile)

@pytest.fixture(scope="module")
def output_dir(tmp_path_factory) -> Path:
    return build_site(tmp_path_factory.mktemp("turnstile"), "publishconf.py")


FORM_ID = re.compile(r'action="?https://forms\.rnaforecast\.com/([\w-]+)')


def test_every_form_on_the_site_has_an_action(output_dir):
    """A form id without an action would render without a widget and be refused for
    everyone once the handler's secret is set."""
    found = set()
    for page in Path(output_dir).rglob('*.html'):
        found |= set(FORM_ID.findall(page.read_text(encoding='utf-8')))
    assert found, 'no handler forms found at all'
    assert found <= set(turnstile.ACTIONS), found - set(turnstile.ACTIONS)


def test_no_sitekey_leaves_the_page_alone():
    page = ('<form action="https://forms.rnaforecast.com/mtw-contact">'
            '<button type="submit">Send</button></form>')
    assert turnstile.protect_forms(page, '') == (page, 0)


def test_the_widget_carries_the_form_action_before_the_submit_button():
    page = ('<form method="post" action="https://forms.rnaforecast.com/mtw-guide-feedback">'
            '<textarea name="note"></textarea><button class="btn" type="submit">Send</button>'
            '</form>')
    out, count = turnstile.protect_forms(page, 'site-key')
    assert count == 1
    assert out.count(turnstile.SCRIPT) == 1
    assert 'data-action="feedback"' in out and 'data-sitekey="site-key"' in out
    assert out.index('cf-turnstile') < out.index('type="submit"')
