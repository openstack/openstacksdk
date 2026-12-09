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

from unittest import mock

from keystoneauth1 import adapter

from openstack import exceptions
from openstack.resource_optimization.v1 import _common
from openstack.tests.unit import base


class FakeResource(_common.Resource):
    resource_key = None
    resources_key = 'resources'
    base_path = '/resources'

    allow_list = True


class TestResource(base.TestCase):
    @mock.patch.object(exceptions, 'raise_from_response', mock.Mock())
    def test_list(self):
        sot = FakeResource()
        session = mock.Mock(spec=adapter.Adapter, default_microversion=None)
        session.get.return_value.json.return_value = {'resources': []}

        result = list(sot.list(session))

        self.assertEqual(0, len(result))
        session.get.assert_called_once_with(
            '/resources',
            headers={'Accept': 'application/json'},
            params={},
            microversion=None,
        )

    @mock.patch.object(exceptions, 'raise_from_response', mock.Mock())
    def test_list_details(self):
        sot = FakeResource()
        session = mock.Mock(spec=adapter.Adapter, default_microversion=None)
        session.get.return_value.json.return_value = {'resources': []}

        result = list(sot.list(session, details=True))

        self.assertEqual(0, len(result))
        session.get.assert_called_once_with(
            '/resources/detail',
            headers={'Accept': 'application/json'},
            params={},
            microversion=None,
        )
