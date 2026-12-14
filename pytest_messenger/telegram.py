import json

import requests


def add_telegram_options(parser):
    group = parser.getgroup('pytest-messenger[telegram]')
    group.addoption(
        '--telegram_token',
        action='store',
        dest='telegram_token',
        default=None,
        help='Telegram bot token for reporting'
    )
    group.addoption(
        '--telegram_chat_id',
        action='store',
        dest='telegram_chat_id',
        default=None,
        help='Telegram chat ID for reporting'
    )
    group.addoption(
        '--telegram_report_link',
        action='store',
        dest='telegram_report_link',
        default=None,
        help='Set the report link'
    )
    group.addoption(
        '--telegram_timeout',
        action='store',
        dest='telegram_timeout',
        default=10,
        help='Set the report send timeout'
    )


def telegram_send_message(test_result, config, exitstatus):
    token = config.option.telegram_token
    chat_id = config.option.telegram_chat_id
    report_link = config.option.telegram_report_link
    timeout = config.option.telegram_timeout

    final_results = 'Passed=%s Failed=%s Skipped=%s Error=%s XFailed=%s XPassed=%s' % (
        test_result.passed,
        test_result.failed,
        test_result.skipped,
        test_result.error,
        test_result.xfailed,
        test_result.xpassed,
    )

    if report_link:
        final_results = '%s\n%s' % (report_link, final_results)

    payload = {
        'chat_id': chat_id,
        'text': final_results,
        'disable_web_page_preview': True,
    }

    requests.post(
        'https://api.telegram.org/bot%s/sendMessage' % token,
        data=json.dumps(payload),
        headers={'Content-Type': 'application/json'},
        timeout=timeout,
    )
