import pytest

from .slack import slack_send_message, add_slack_options
from .dingtalk import ding_send_message, add_ding_options
from .discord import discord_send_message, add_discord_options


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
    rerun_summary: str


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
    test_result.rerun_summary = ''
    if config.pluginmanager.hasplugin('rerunfailures'):
        reruns = terminalreporter.stats.get('rerun', [])
        if reruns:
            rerun_ids = {report.nodeid for report in reruns}
            passed_ids = {report.nodeid for report in terminalreporter.stats.get('passed', [])}
            unsuccessful_ids = {
                report.nodeid
                for outcome in ('failed', 'error', 'skipped', 'xfailed', 'xpassed')
                for report in terminalreporter.stats.get(outcome, [])
            }
            flaky = len((rerun_ids & passed_ids) - unsuccessful_ids)
            test_result.rerun_summary = ' Reruns=%s Flaky=%s' % (len(reruns), flaky)
    if config.option.slack_hook:
        slack_send_message(test_result, config, exitstatus)
    if config.option.ding_secret and config.option.ding_access_token:
        ding_send_message(test_result, config, exitstatus)
    if config.option.discord_webhook:
        discord_send_message(test_result, config, exitstatus)
