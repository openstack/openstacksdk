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

from openstack.resource_optimization.v1 import data_model
from openstack.tests.unit import base

NODE_UUID = '253e5dd0-9384-41ab-af13-4f2c2ce26112'
SERVER_UUID = '1bf91464-9b41-428d-a11e-af691e5563bb'

FAKE: dict[str, Any] = {
    'context': [
        {
            'node_uuid': NODE_UUID,
            'node_hostname': 'controller',
            'node_status': 'enabled',
            'server_uuid': SERVER_UUID,
            'server_name': 'test-server',
            'server_state': 'active',
            'server_pinned_az': 'nova',
            'server_flavor_extra_specs': {'hw_rng:allowed': True},
        }
    ]
}


class TestDataModel(base.TestCase):
    def test_basic(self):
        sot = data_model.DataModel()
        self.assertIsNone(sot.resource_key)
        self.assertIsNone(sot.resources_key)
        self.assertEqual('/data_model', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertFalse(sot.allow_list)
        self.assertFalse(sot.allow_patch)
        self.assertFalse(sot.requires_id)
        self.assertEqual('1.3', sot._min_microversion)
        self.assertEqual('1.6', sot._max_microversion)

    def test_instantiate(self):
        sot = data_model.DataModel(**FAKE)

        self.assertEqual(FAKE['context'], sot.context)
        self.assertEqual(NODE_UUID, sot.context[0]['node_uuid'])
        self.assertEqual(SERVER_UUID, sot.context[0]['server_uuid'])
        self.assertEqual('nova', sot.context[0]['server_pinned_az'])
        self.assertEqual(
            {'hw_rng:allowed': True},
            sot.context[0]['server_flavor_extra_specs'],
        )
