# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import concurrent.futures
import logging
import sys
import warnings
from typing import Any, cast
from unittest import mock

import ddt
import fixtures
from keystoneauth1 import adapter as ks_adapter
from keystoneauth1 import exceptions as ks_exceptions
import os_service_types

import openstack
from openstack import exceptions
from openstack.tests.unit import base
from openstack import utils
from openstack import warnings as os_warnings


class Test_enable_logging(base.TestCase):
    def setUp(self):
        super().setUp()
        self.openstack_logger = mock.Mock()
        self.openstack_logger.handlers = []
        self.ksa_logger_root = mock.Mock()
        self.ksa_logger_root.handlers = []
        self.ksa_logger_1 = mock.Mock()
        self.ksa_logger_1.handlers = []
        self.ksa_logger_2 = mock.Mock()
        self.ksa_logger_2.handlers = []
        self.ksa_logger_3 = mock.Mock()
        self.ksa_logger_3.handlers = []
        self.urllib3_logger = mock.Mock()
        self.urllib3_logger.handlers = []
        self.stevedore_logger = mock.Mock()
        self.stevedore_logger.handlers = []
        self.fake_get_logger = mock.Mock()
        self.fake_get_logger.side_effect = [
            self.openstack_logger,
            self.ksa_logger_root,
            self.urllib3_logger,
            self.stevedore_logger,
            self.ksa_logger_1,
            self.ksa_logger_2,
            self.ksa_logger_3,
        ]
        self.useFixture(
            fixtures.MonkeyPatch('logging.getLogger', self.fake_get_logger)
        )

    def _console_tests(self, level, debug, stream):
        openstack.enable_logging(debug=debug, stream=stream)

        self.assertEqual(self.openstack_logger.addHandler.call_count, 1)
        self.openstack_logger.setLevel.assert_called_with(level)

    def _file_tests(self, level, debug):
        file_handler = mock.Mock()
        self.useFixture(
            fixtures.MonkeyPatch('logging.FileHandler', file_handler)
        )
        fake_path = "fake/path.log"

        openstack.enable_logging(debug=debug, path=fake_path)

        file_handler.assert_called_with(fake_path)
        self.assertEqual(self.openstack_logger.addHandler.call_count, 1)
        self.openstack_logger.setLevel.assert_called_with(level)

    def test_none(self):
        openstack.enable_logging(debug=True)
        self.fake_get_logger.assert_has_calls([])
        self.openstack_logger.setLevel.assert_called_with(logging.DEBUG)
        self.assertEqual(self.openstack_logger.addHandler.call_count, 1)
        self.assertIsInstance(
            self.openstack_logger.addHandler.call_args_list[0][0][0],
            logging.StreamHandler,
        )

    def test_debug_console_stderr(self):
        self._console_tests(logging.DEBUG, True, sys.stderr)

    def test_warning_console_stderr(self):
        self._console_tests(logging.INFO, False, sys.stderr)

    def test_debug_console_stdout(self):
        self._console_tests(logging.DEBUG, True, sys.stdout)

    def test_warning_console_stdout(self):
        self._console_tests(logging.INFO, False, sys.stdout)

    def test_debug_file(self):
        self._file_tests(logging.DEBUG, True)

    def test_warning_file(self):
        self._file_tests(logging.INFO, False)


class Test_urljoin(base.TestCase):
    def test_strings(self):
        root = "http://www.example.com"
        leaves = "foo", "bar"

        result = utils.urljoin(root, *leaves)
        self.assertEqual(result, "http://www.example.com/foo/bar")

    def test_with_none(self):
        root = "http://www.example.com"
        leaves = "foo", None

        result = utils.urljoin(root, *leaves)
        self.assertEqual(result, "http://www.example.com/foo/")

    def test_unicode_strings(self):
        root = "http://www.example.com"
        leaves = "ascii", "extra_chars-™"

        try:
            result = utils.urljoin(root, *leaves)
        except Exception:
            self.fail("urljoin failed on unicode strings")

        self.assertEqual(result, "http://www.example.com/ascii/extra_chars-™")


class TestSupportsMicroversion(base.TestCase):
    fake_adapter: ks_adapter.Adapter

    def setUp(self):
        super().setUp()
        adapter = mock.Mock(spec=['get_endpoint_data'])
        self.endpoint_data = mock.Mock(
            spec=['min_microversion', 'max_microversion'],
            min_microversion='1.1',
            max_microversion='1.99',
        )
        adapter.get_endpoint_data.return_value = self.endpoint_data
        self.fake_adapter = cast(ks_adapter.Adapter, adapter)

    def test_requested_supported_no_default(self):
        self.fake_adapter.default_microversion = None
        self.assertTrue(utils.supports_microversion(self.fake_adapter, '1.2'))

    def test_requested_not_supported_no_default(self):
        self.fake_adapter.default_microversion = None
        self.assertFalse(utils.supports_microversion(self.fake_adapter, '2.2'))

    def test_requested_not_supported_no_default_exception(self):
        self.fake_adapter.default_microversion = None
        self.assertRaises(
            exceptions.SDKException,
            utils.supports_microversion,
            self.fake_adapter,
            '2.2',
            True,
        )

    def test_requested_supported_higher_default(self):
        self.fake_adapter.default_microversion = '1.8'
        self.assertTrue(utils.supports_microversion(self.fake_adapter, '1.6'))

    def test_requested_supported_equal_default(self):
        self.fake_adapter.default_microversion = '1.8'
        self.assertTrue(utils.supports_microversion(self.fake_adapter, '1.8'))

    def test_requested_supported_lower_default(self):
        self.fake_adapter.default_microversion = '1.2'
        self.assertFalse(utils.supports_microversion(self.fake_adapter, '1.8'))

    def test_requested_supported_lower_default_exception(self):
        self.fake_adapter.default_microversion = '1.2'
        self.assertRaises(
            exceptions.SDKException,
            utils.supports_microversion,
            self.fake_adapter,
            '1.8',
            True,
        )

    @mock.patch('openstack.utils.supports_microversion')
    def test_require_microversion(self, sm_mock):
        utils.require_microversion(self.fake_adapter, '1.2')
        sm_mock.assert_called_with(
            self.fake_adapter, '1.2', raise_exception=True
        )


@ddt.ddt
class TestSelectMicroversion(base.TestCase):
    @ddt.data(
        (None, None, None, '1.99', None),
        (None, '1.42', None, '1.99', '1.42'),
        (None, '1.42', None, '1.20', '1.20'),
        (None, '1.42', None, None, None),
        (None, None, '1.10', '1.99', '1.10'),
        ('1.6', None, None, '1.99', '1.6'),
        ('1.6', '1.42', None, '1.99', '1.42'),
        ('1.6', '1.42', None, '1.10', '1.10'),
        ('1.6', '1.42', None, '1.6', '1.6'),
        ('1.6', '1.42', '1.6', '1.99', '1.6'),
        ('1.6', '1.42', '1.10', '1.99', '1.10'),
        ('1.6', '1.42', '1.99', '1.99', '1.99'),
        ('1.6', '1.42', 'latest', '1.99', 'latest'),
    )
    @ddt.unpack
    def test_select(
        self, minimum, preferred, default, server_maximum, expected
    ):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = default
        session.get_endpoint_data.return_value = mock.Mock(
            min_microversion='1.0', max_microversion=server_maximum
        )

        self.assertEqual(
            expected,
            utils.select_microversion(
                session, minimum=minimum, preferred=preferred
            ),
        )
        if default or (minimum is None and preferred is None):
            session.get_endpoint_data.assert_not_called()

    @ddt.data(
        ('1.5', '1.42', '1.99'),
        (None, '1.42', '1.5'),
        (None, '1.5', '1.99'),
        (None, '1.42', None),
        (None, None, '1.5'),
    )
    @ddt.unpack
    def test_minimum_not_supported(self, default, preferred, server_maximum):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = default
        session.get_endpoint_data.return_value = mock.Mock(
            min_microversion='1.0', max_microversion=server_maximum
        )

        self.assertRaisesRegex(
            exceptions.NotSupported,
            'API microversion 1.6 is required',
            utils.select_microversion,
            session,
            minimum='1.6',
            preferred=preferred,
        )

    @ddt.data(None, '1.6')
    def test_discovery_failure(self, minimum):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = None
        session.service_type = 'test'
        session.get_endpoint_data.side_effect = (
            ks_exceptions.discovery.DiscoveryFailure()
        )

        if minimum is None:
            self.assertIsNone(
                utils.select_microversion(session, preferred='1.42')
            )
        else:
            self.assertRaises(
                exceptions.NotSupported,
                utils.select_microversion,
                session,
                minimum=minimum,
            )

    @ddt.data(
        # Cap negotiated versions and explicit defaults, but never raise them.
        (None, '1.42', '1.99', '1.10', '1.10'),
        ('1.42', '1.6', '1.99', '1.10', '1.10'),
        ('1.6', '1.42', '1.99', '1.10', '1.6'),
        ('1.10', '1.42', '1.99', '1.10', '1.10'),
        (None, '1.42', '1.8', '1.10', '1.8'),
        # A cap alone does not select a version or require discovery.
        (None, None, '1.99', '1.10', None),
        # Unavailable negotiation still allows the base version.
        (None, '1.42', None, '1.10', None),
    )
    @ddt.unpack
    def test_maximum(
        self, default, preferred, server_maximum, maximum, expected
    ):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = default
        session.get_endpoint_data.return_value = mock.Mock(
            min_microversion='1.0', max_microversion=server_maximum
        )

        self.assertEqual(
            expected,
            utils.select_microversion(
                session, preferred=preferred, maximum=maximum
            ),
        )
        if default or preferred is None:
            session.get_endpoint_data.assert_not_called()

    @ddt.data(None, '1.6', '1.42')
    def test_conflicting_bounds(self, default):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = default
        self.assertRaisesRegex(
            exceptions.NotSupported,
            'Maximum API microversion 1.10 is lower than .*minimum 1.20',
            utils.select_microversion,
            session,
            minimum='1.20',
            preferred='1.42',
            maximum='1.10',
        )
        session.get_endpoint_data.assert_not_called()

    def test_minimum_with_maximum(self):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = '1.42'
        self.assertEqual(
            '1.10',
            utils.select_microversion(session, minimum='1.10', maximum='1.10'),
        )
        session.default_microversion = '1.6'
        self.assertRaises(
            exceptions.NotSupported,
            utils.select_microversion,
            session,
            minimum='1.10',
            maximum='1.20',
        )

    def test_default_already_validated(self):
        session = mock.Mock(spec=ks_adapter.Adapter)
        session.default_microversion = '1.10'
        session.get_endpoint_data.side_effect = AssertionError(
            'A configured default should not trigger discovery again'
        )
        self.assertEqual(
            '1.10',
            utils.select_microversion(
                session, minimum='1.6', preferred='1.42'
            ),
        )


class TestPickMicroversion(base.TestCase):
    @mock.patch.object(utils, 'select_microversion', return_value='1.6')
    def test_deprecated_wrapper(self, select):
        session = mock.Mock(spec=ks_adapter.Adapter)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            self.assertEqual('1.6', utils.pick_microversion(session, '1.6'))

        select.assert_called_once_with(session, minimum='1.6')
        self.assertEqual(1, len(caught))
        self.assertIs(caught[0].category, os_warnings.RemovedInSDK60Warning)
        self.assertIn('select_microversion', str(caught[0].message))
        self.assertEqual(__file__, caught[0].filename)


class TestMaximumSupportedMicroversion(base.TestCase):
    fake_adapter: ks_adapter.Adapter

    def setUp(self):
        super().setUp()
        adapter = mock.Mock(spec=['get_endpoint_data'])
        self.endpoint_data = mock.Mock(
            spec=['min_microversion', 'max_microversion'],
            min_microversion=None,
            max_microversion='1.99',
        )
        adapter.get_endpoint_data.return_value = self.endpoint_data
        self.fake_adapter = cast(ks_adapter.Adapter, adapter)

    def test_with_none(self):
        self.assertIsNone(
            utils.maximum_supported_microversion(self.fake_adapter, None)
        )

    def test_with_value(self):
        self.assertEqual(
            '1.42',
            utils.maximum_supported_microversion(self.fake_adapter, '1.42'),
        )

    def test_value_more_than_max(self):
        self.assertEqual(
            '1.99',
            utils.maximum_supported_microversion(self.fake_adapter, '1.104'),
        )

    def test_value_less_than_min(self):
        self.endpoint_data.min_microversion = '1.42'
        self.assertIsNone(
            utils.maximum_supported_microversion(self.fake_adapter, '1.2')
        )


class TestOsServiceTypesVersion(base.TestCase):
    def test_ost_version(self):
        ost_version = '2024-05-08T19:22:13.804707'
        self.assertEqual(
            ost_version,
            os_service_types.ServiceTypes().version,
            "This project must be pinned to the latest version of "
            "os-service-types. Please bump requirements.txt accordingly.",
        )


class TestTinyDAG(base.TestCase):
    test_graph = {
        'a': ['b', 'd', 'f'],
        'b': ['c', 'd'],
        'c': ['d'],
        'd': ['e'],
        'e': [],
        'f': ['e'],
        'g': ['e'],
    }

    @classmethod
    def _create_tinydag(cls, data):
        sot = utils.TinyDAG()
        for k, v in data.items():
            sot.add_node(k)
            for dep in v:
                sot.add_edge(k, dep)
        return sot

    def _verify_order(self, test_graph, test_list):
        for k, v in test_graph.items():
            for dep in v:
                self.assertTrue(test_list.index(k) < test_list.index(dep))

    def test_topological_sort(self):
        sot = self._create_tinydag(self.test_graph)
        sorted_list = sot.topological_sort()
        self._verify_order(sot.graph, sorted_list)
        self.assertEqual(len(self.test_graph.keys()), len(sorted_list))

    def test_walk(self):
        sot = self._create_tinydag(self.test_graph)
        sorted_list = []
        for node in sot.walk():
            sorted_list.append(node)
            sot.node_done(node)
        self._verify_order(sot.graph, sorted_list)
        self.assertEqual(len(self.test_graph.keys()), len(sorted_list))

    def test_walk_parallel(self):
        sot = self._create_tinydag(self.test_graph)
        sorted_list: list[Any] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
            for node in sot.walk(timeout=1):
                executor.submit(test_walker_fn, sot, node, sorted_list)
        self._verify_order(sot.graph, sorted_list)
        self.assertEqual(len(self.test_graph.keys()), len(sorted_list))

    def test_walk_raise(self):
        sot = self._create_tinydag(self.test_graph)
        bad_node = 'f'
        with self.assertRaises(exceptions.SDKException):
            for node in sot.walk(timeout=1):
                if node != bad_node:
                    sot.node_done(node)

    def test_add_node_after_edge(self):
        sot = utils.TinyDAG()
        sot.add_node('a')
        sot.add_edge('a', 'b')
        sot.add_node('a')
        self.assertEqual(sot._graph['a'], set('b'))


def test_walker_fn(graph, node, lst):
    lst.append(node)
    graph.node_done(node)


class TestGetFileSize(base.TestCase):
    def test_get_file_size_with_seekable_file(self):
        """Test get_file_size with a file-like object that supports
        seek/tell."""
        # Create a mock file object that supports seek and tell
        mock_file = mock.Mock()
        mock_file.seekable.return_value = True
        mock_file.tell.side_effect = [
            0,
            1024,
            0,
        ]  # Initial, after seek, after reset

        size = utils.get_file_size(mock_file)

        self.assertEqual(size, 1024)
        mock_file.seek.assert_has_calls(
            [
                mock.call(0, 2),  # SEEK_END
                mock.call(0),  # Reset to original position
            ]
        )

    def test_get_file_size_with_non_seekable_file(self):
        """Test get_file_size with a file-like object that doesn't
        support seek."""
        # Create a mock file object that doesn't support seek
        mock_file = mock.Mock()
        mock_file.seekable.return_value = False

        size = utils.get_file_size(mock_file)

        self.assertIsNone(size)
        mock_file.tell.assert_not_called()
        mock_file.seek.assert_not_called()

    def test_get_file_size_with_pipe_error(self):
        """Test get_file_size with a pipe (ESPIPE error)."""
        # Create a mock file object that raises ESPIPE
        mock_file = mock.Mock()
        mock_file.seekable.return_value = True
        mock_file.tell.side_effect = [0]
        mock_file.seek.side_effect = OSError(29, "Illegal seek")  # ESPIPE

        size = utils.get_file_size(mock_file)

        self.assertIsNone(size)

    def test_get_file_size_with_other_io_error(self):
        """Test get_file_size with other IO errors."""
        # Create a mock file object that raises a different IO error
        mock_file = mock.Mock()
        mock_file.seekable.return_value = True
        mock_file.tell.side_effect = [0]
        mock_file.seek.side_effect = OSError(2, "No such file")  # ENOENT

        self.assertRaises(OSError, utils.get_file_size, mock_file)

    def test_get_file_size_with_bytes_object(self):
        """Test get_file_size with a bytes object."""
        data = b"test data"

        size = utils.get_file_size(data)

        self.assertIsNone(size)  # bytes objects don't have seek/tell

    def test_get_file_size_with_string_object(self):
        """Test get_file_size with a string object."""
        data = "test data"

        size = utils.get_file_size(data)

        self.assertIsNone(size)  # string objects don't have seek/tell
