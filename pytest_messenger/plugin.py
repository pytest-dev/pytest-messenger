import pytest

from .slack import slack_send_message, add_slack_options
from .dingtalk import ding_send_message, add_ding_options
from .discord import discord_send_message, add_discord_options
from .telegram import telegram_send_message, add_telegram_options


def pytest_addoption(parser):
    add_slack_options(parser)
    add_ding_options(parser)
    add_discord_options(parser)
    add_telegram_options(parser)


class TestResult:
    failed: int
    passed: int
    skipped: int
    error: int
    xfailed: int
    xpassed: int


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
    if config.option.slack_hook:
        slack_send_message(test_result, config, exitstatus)
    if config.option.ding_secret and config.option.ding_access_token:
        ding_send_message(test_result, config, exitstatus)
    if config.option.discord_webhook:
        discord_send_message(test_result, config, exitstatus)
    if config.option.telegram_token and config.option.telegram_chat_id:
        telegram_send_message(test_result, config, exitstatus)
