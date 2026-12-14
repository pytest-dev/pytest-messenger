import pytest

from .slack import slack_send_message, add_slack_options
from .dingtalk import ding_send_message, add_ding_options
from .discord import discord_send_message, add_discord_options


def _describe_test_report(report):
    node_id = getattr(report, 'nodeid', None) or str(report)
    longrepr = getattr(report, 'longrepr', None)
    if hasattr(longrepr, 'reprcrash') and getattr(longrepr.reprcrash, 'message', None):
        message = longrepr.reprcrash.message.strip()
        if message and ('assert ' in message or 'fixture ' in message or 'not found' in message):
            return '%s: %s' % (node_id, message)

    longrepr_text = getattr(report, 'longreprtext', None)
    if not longrepr_text:
        return node_id

    for line in longrepr_text.splitlines():
        line = line.strip()
        if not line or line == node_id:
            continue
        if line.startswith('E '):
            line = line[2:].strip()
        if line.startswith('file ') or line.startswith('[') or ' -- Python ' in line:
            continue
        if line.startswith('assert ') or 'fixture ' in line or 'not found' in line:
            return '%s: %s' % (node_id, line)
    return node_id


def pytest_addoption(parser):
    add_slack_options(parser)
    add_ding_options(parser)
    add_discord_options(parser)


class TestResult:
    failed: int
    passed: int
    skipped: int
    error: int
    xfailed: int
    xpassed: int
    failed_details: list
    error_details: list


@pytest.hookimpl(hookwrapper=True)
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    yield
    # special check for pytest-xdist plugin, cause we do not want to send report for each worker.
    if hasattr(terminalreporter.config, 'workerinput'):
        return
    test_result = TestResult()
    test_result.failed = len(terminalreporter.stats.get('failed', []))
    test_result.passed = len(terminalreporter.stats.get('passed', []))
    test_result.skipped = len(terminalreporter.stats.get('skipped', []))
    test_result.error = len(terminalreporter.stats.get('error', []))
    test_result.xfailed = len(terminalreporter.stats.get("xfailed", []))
    test_result.xpassed = len(terminalreporter.stats.get("xpassed", []))
    test_result.failed_details = [_describe_test_report(report) for report in terminalreporter.stats.get('failed', [])]
    test_result.error_details = [_describe_test_report(report) for report in terminalreporter.stats.get('error', [])]
    if config.option.slack_hook:
        slack_send_message(test_result, config, exitstatus)
    if config.option.ding_secret and config.option.ding_access_token:
        ding_send_message(test_result, config, exitstatus)
    if config.option.discord_webhook:
        discord_send_message(test_result, config, exitstatus)
