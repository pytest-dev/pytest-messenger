import json

import mock
import pytest


@pytest.mark.parametrize('messenger,args', [
    ('slack', ['--slack_hook', 'http://example.test']),
    ('discord', ['--discord_webhook', 'http://example.test']),
    ('ding', ['--ding_secret', 'secret', '--ding_access_token', 'token']),
])
def test_reruns_in_report(testdir, messenger, args):
    pytest.importorskip('pytest_rerunfailures')
    testdir.makepyfile(
        """
        attempts = 0

        def test_flaky():
            global attempts
            attempts += 1
            assert attempts == 3

        def test_failed():
            assert False
        """
    )
    with mock.patch('requests.post') as post:
        result = testdir.runpytest('--reruns', '2', *args)
    result.assert_outcomes(passed=1, failed=1)
    if messenger == 'ding':
        text = post.call_args[1]['json']['text']['content']
    else:
        payload = json.loads(post.call_args[1]['data'])
        text = (payload['attachments'][0]['text'] if messenger == 'slack'
                else payload['embeds'][0]['description'])
    assert text == 'Passed=1 Failed=1 Skipped=0 Error=0 XFailed=0 XPassed=0 Reruns=4 Flaky=1'


def test_rerun_with_final_teardown_error_is_not_flaky(testdir):
    pytest.importorskip('pytest_rerunfailures')
    testdir.makepyfile(
        """
        import pytest

        @pytest.fixture
        def broken_teardown():
            yield
            assert False

        def test_error(broken_teardown):
            pass
        """
    )
    with mock.patch('requests.post') as post:
        result = testdir.runpytest('--reruns', '1', '--discord_webhook', 'http://example.test')
    result.assert_outcomes(passed=2, errors=1)
    text = json.loads(post.call_args[1]['data'])['embeds'][0]['description']
    assert text.endswith('Reruns=1 Flaky=0')


def test_reruns_with_xdist(testdir):
    pytest.importorskip('pytest_rerunfailures')
    pytest.importorskip('xdist')
    testdir.makepyfile(
        """
        attempts = 0

        def test_flaky():
            global attempts
            attempts += 1
            assert attempts == 2
        """
    )
    with mock.patch('requests.post') as post:
        result = testdir.runpytest('-n', '2', '--reruns', '1', '--discord_webhook', 'http://example.test')
    result.assert_outcomes(passed=1)
    post.assert_called_once()
    text = json.loads(post.call_args[1]['data'])['embeds'][0]['description']
    assert text.endswith('Reruns=1 Flaky=1')


def test_only_failed_does_not_send_flaky_passes(testdir):
    pytest.importorskip('pytest_rerunfailures')
    testdir.makepyfile(
        """
        attempts = 0

        def test_flaky():
            global attempts
            attempts += 1
            assert attempts == 2
        """
    )
    with mock.patch('requests.post') as post:
        result = testdir.runpytest('--reruns', '1', '--slack_hook', 'http://example.test', '--only_failed', 'true')
    result.assert_outcomes(passed=1)
    post.assert_not_called()


def test_rerun_plugin_disabled(testdir):
    testdir.makepyfile('def test_pass(): pass')
    with mock.patch('requests.post') as post:
        result = testdir.runpytest('-p', 'no:rerunfailures', '--discord_webhook', 'http://example.test')
    result.assert_outcomes(passed=1)
    text = json.loads(post.call_args[1]['data'])['embeds'][0]['description']
    assert text == 'Passed=1 Failed=0 Skipped=0 Error=0 XFailed=0 XPassed=0'
