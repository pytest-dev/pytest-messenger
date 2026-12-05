=================
pytest-messenger
=================

ex pytest-slack

.. image:: https://img.shields.io/pypi/v/pytest-messenger.svg
        :target: https://pypi.python.org/pypi/pytest-messenger

.. image:: https://codecov.io/gh/pytest-dev/pytest-messenger/branch/master/graph/badge.svg
        :target: https://codecov.io/gh/pytest-dev/pytest-messenger

.. image:: https://pyup.io/repos/github/pytest-dev/pytest-messenger/shield.svg
        :target: https://pyup.io/repos/github/pytest-dev/pytest-messenger/
        :alt: Updates




Pytest to IM reporting plugin

Supported messengers and links to the usage:

* `Slack <https://github.com/pytest-dev/pytest-messenger/wiki/Slack>`_
* `Ding Talk <https://github.com/pytest-dev/pytest-messenger/wiki/DingTalk>`_
* Telegram - soon


.. image:: https://raw.githubusercontent.com/pytest-dev/pytest-messenger/master/img/demo.gif 
     :align: center


Requirements
------------

* Requests
* Python >= 3.6



Installation
------------

You can install "pytest-messenger" via `pip`_::

    $ pip install pytest-messenger

When pytest-rerunfailures is installed and tests are rerun, reports include
``Reruns`` (the number of rerun outcomes) and ``Flaky`` (the number of tests
that eventually passed after a rerun). Slack's ``--only_failed`` behavior is
unchanged.





Issues
------

If you encounter any problems, please `file an issue`_ along with a detailed description.


Credits
-------

[ ~ Dependencies scanned by PyUp.io ~ ]

.. _`file an issue`: https://github.com/pytest-dev/pytest-messenger/issues
.. _`pytest`: https://github.com/pytest-dev/pytest
.. _`tox`: https://tox.readthedocs.io/en/latest/
.. _`pip`: https://pypi.python.org/pypi/pip/
