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

from openstack.baremetal.v1 import port
from openstack.tests.unit import base


FAKE: dict[str, Any] = {
    "address": "11:11:11:11:11:11",
    "available_for_dynamic_portgroup": True,
    "created_at": "2016-08-18T22:28:49.946416+00:00",
    "description": "Physical network",
    "extra": {},
    "internal_info": {},
    "is_smartnic": True,
    "links": [
        {"href": "http://127.0.0.1:6385/v1/ports/<PORT_ID>", "rel": "self"},
        {"href": "http://127.0.0.1:6385/ports/<PORT_ID>", "rel": "bookmark"},
    ],
    "local_link_connection": {
        "port_id": "Ethernet3/1",
        "switch_id": "0a:1b:2c:3d:4e:5f",
        "switch_info": "switch1",
    },
    "name": "port_name",
    "node_uuid": "6d85703a-565d-469a-96ce-30b6de53079d",
    "portgroup_uuid": "e43c722c-248e-4c6e-8ce8-0d8ff129387a",
    "pxe_enabled": True,
    "updated_at": None,
    "uuid": "d2b30520-907d-46c8-bfee-c5586e6fb3a1",
}


class TestPort(base.TestCase):
    def test_basic(self):
        sot = port.Port()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('ports', sot.resources_key)
        self.assertEqual('/ports', sot.base_path)
        self.assertTrue(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertTrue(sot.allow_commit)
        self.assertTrue(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertEqual('PATCH', sot.commit_opts.method)
        self.assertDictEqual(
            {
                'address': 'address',
                'conductor_groups': 'conductor_groups',
                'fields': {'format': 'csv'},
                'limit': 'limit',
                'marker': 'marker',
                'node': 'node',
                'node_id': 'node_uuid',
                'portgroup': 'portgroup',
                'shard': 'shard',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = port.PortDetail(**FAKE)
        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['address'], sot.address)
        self.assertEqual(
            FAKE['available_for_dynamic_portgroup'],
            sot.is_available_for_dynamic_portgroup,
        )
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['extra'], sot.extra)
        self.assertEqual(FAKE['internal_info'], sot.internal_info)
        self.assertEqual(FAKE['is_smartnic'], sot.is_smartnic)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(
            FAKE['local_link_connection'], sot.local_link_connection
        )
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['node_uuid'], sot.node_id)
        self.assertEqual(FAKE['portgroup_uuid'], sot.port_group_id)
        self.assertEqual(FAKE['pxe_enabled'], sot.is_pxe_enabled)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)

    def test_list_conductor_groups(self):
        self.port = port.Port()
        self.session = mock.Mock(
            spec=adapter.Adapter, default_microversion=None
        )

        self.session.default_microversion = float(self.port._max_microversion)
        self.session.get.return_value.status_code = 200
        self.session.get.return_value.json.return_value = {'ports': []}

        result = list(
            self.port.list(
                self.session,
                details=False,
                conductor_groups=['group1', 'group2'],
                allow_unknown_params=True,
            )
        )
        self.assertEqual(0, len(result))
        self.session.get.assert_called_once_with(
            '/ports',
            headers={'Accept': 'application/json'},
            params={'conductor_groups': ['group1', 'group2']},
            microversion=float(self.port._max_microversion),
        )
