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

from typing import Any
from unittest import mock

from keystoneauth1 import adapter

from openstack.baremetal.v1 import _common
from openstack.baremetal.v1 import driver
from openstack import exceptions
from openstack.tests.unit import base


FAKE: dict[str, Any] = {
    "hosts": ["897ab1dad809"],
    "links": [
        {
            "href": "http://127.0.0.1:6385/v1/drivers/agent_ipmitool",
            "rel": "self",
        },
        {
            "href": "http://127.0.0.1:6385/drivers/agent_ipmitool",
            "rel": "bookmark",
        },
    ],
    "name": "agent_ipmitool",
    "properties": [
        {
            "href": "http://127.0.0.1:6385/v1/drivers/agent_ipmitool/properties",
            "rel": "self",
        },
        {
            "href": "http://127.0.0.1:6385/drivers/agent_ipmitool/properties",
            "rel": "bookmark",
        },
    ],
    "type": "dynamic",
}


class TestDriver(base.TestCase):
    def test_basic(self):
        sot = driver.Driver()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('drivers', sot.resources_key)
        self.assertEqual('/drivers', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertDictEqual(
            {
                'details': 'detail',
                'type': 'type',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = driver.Driver(**FAKE)
        self.assertEqual(FAKE['name'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['type'], sot.type)
        self.assertEqual(FAKE['hosts'], sot.hosts)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['properties'], sot.properties)

    @mock.patch.object(exceptions, 'raise_from_response', mock.Mock())
    def test_list_vendor_passthru(self):
        self.session = mock.Mock(spec=adapter.Adapter)
        sot = driver.Driver(**FAKE)
        fake_vendor_passthru_info = {
            'fake_vendor_method': {
                'async': True,
                'attach': False,
                'description': "Fake function that does nothing in background",
                'http_methods': ['GET', 'PUT', 'POST', 'DELETE'],
            }
        }
        self.session.get.return_value.json.return_value = (
            fake_vendor_passthru_info
        )
        result = sot.list_vendor_passthru(self.session)
        self.session.get.assert_called_once_with(
            'drivers/{driver_name}/vendor_passthru/methods'.format(
                driver_name=FAKE["name"]
            ),
            headers=mock.ANY,
        )
        self.assertEqual(result, fake_vendor_passthru_info)

    @mock.patch.object(exceptions, 'raise_from_response', mock.Mock())
    def test_call_vendor_passthru(self):
        self.session = mock.Mock(spec=adapter.Adapter)
        sot = driver.Driver(**FAKE)
        # GET
        sot.call_vendor_passthru(self.session, 'GET', 'fake_vendor_method')
        self.session.get.assert_called_once_with(
            'drivers/{}/vendor_passthru?method={}'.format(
                FAKE["name"], 'fake_vendor_method'
            ),
            json=None,
            headers=mock.ANY,
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )
        # PUT
        sot.call_vendor_passthru(
            self.session,
            'PUT',
            'fake_vendor_method',
            body={"fake_param_key": "fake_param_value"},
        )
        self.session.put.assert_called_once_with(
            'drivers/{}/vendor_passthru?method={}'.format(
                FAKE["name"], 'fake_vendor_method'
            ),
            json={"fake_param_key": "fake_param_value"},
            headers=mock.ANY,
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )
        # POST
        sot.call_vendor_passthru(
            self.session,
            'POST',
            'fake_vendor_method',
            body={"fake_param_key": "fake_param_value"},
        )
        self.session.post.assert_called_once_with(
            'drivers/{}/vendor_passthru?method={}'.format(
                FAKE["name"], 'fake_vendor_method'
            ),
            json={"fake_param_key": "fake_param_value"},
            headers=mock.ANY,
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )
        # DELETE
        sot.call_vendor_passthru(self.session, 'DELETE', 'fake_vendor_method')
        self.session.delete.assert_called_once_with(
            'drivers/{}/vendor_passthru?method={}'.format(
                FAKE["name"], 'fake_vendor_method'
            ),
            json=None,
            headers=mock.ANY,
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )


class TestDriverProperties(base.TestCase):
    def setUp(self):
        super().setUp()
        self.session = mock.Mock(
            spec=adapter.Adapter, default_microversion='1.86'
        )
        self.session.get.return_value.status_code = 200
        self.driver = driver.Driver(**FAKE)

    def test_get_properties(self):
        fake_properties = {
            'deploy_kernel': 'UUID or URL of the deployment kernel.',
            'ipmi_address': 'IP address or hostname of the node. Required.',
        }
        self.session.get.return_value.json.return_value = fake_properties

        self.assertEqual(
            fake_properties, self.driver.get_properties(self.session)
        )
        self.session.get.assert_called_once_with(
            f'drivers/{FAKE["name"]}/properties',
            headers=mock.ANY,
            microversion='1.86',
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )

    def test_get_raid_logical_disk_properties(self):
        fake_properties = {
            'raid_level': 'RAID level for the logical disk. Required.',
            'size_gb': 'Size in GiB for the logical disk. Required.',
        }
        self.session.get.return_value.json.return_value = fake_properties

        self.assertEqual(
            fake_properties,
            self.driver.get_raid_logical_disk_properties(self.session),
        )
        self.session.get.assert_called_once_with(
            f'drivers/{FAKE["name"]}/raid/logical_disk_properties',
            headers=mock.ANY,
            microversion='1.86',
            retriable_status_codes=_common.RETRIABLE_STATUS_CODES,
        )

    def test_get_raid_logical_disk_properties_unsupported(self):
        self.session.default_microversion = '1.11'
        self.assertRaises(
            exceptions.NotSupported,
            self.driver.get_raid_logical_disk_properties,
            self.session,
        )
        self.session.get.assert_not_called()
