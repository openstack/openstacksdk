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

from openstack.resource_optimization.v1 import action
from openstack.tests.unit import base

ACTION_UUID = '54acc7a0-91b0-46ea-a5f7-4ae2b9df0b0a'
ACTION_PLAN_UUID = '4cbc4ede-0d25-481b-b86e-998dbbd4f8bf'

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    'action_plan_uuid': ACTION_PLAN_UUID,
    'action_type': 'nop',
    'created_at': '2018-04-10T11:59:12.725147+00:00',
    'deleted_at': None,
    'description': 'Logging a NOP message',
    'input_parameters': {'message': 'Welcome'},
    'links': [
        {
            'rel': 'self',
            'href': (
                'http://controller:9322/v1/actions/'
                '54acc7a0-91b0-46ea-a5f7-4ae2b9df0b0a'
            ),
        },
        {
            'rel': 'bookmark',
            'href': (
                'http://controller:9322/actions/'
                '54acc7a0-91b0-46ea-a5f7-4ae2b9df0b0a'
            ),
        },
    ],
    'parents': [],
    'state': 'SUCCEEDED',
    'status_message': None,
    'updated_at': '2018-04-10T11:59:44.026973+00:00',
    'uuid': ACTION_UUID,
}


class TestAction(base.TestCase):
    def test_basic(self):
        sot = action.Action()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('actions', sot.resources_key)
        self.assertEqual('/actions', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertTrue(sot.allow_patch)
        self.assertEqual('1.5', sot._max_microversion)
        self.assertDictEqual(
            {
                'action_plan_uuid': 'action_plan_uuid',
                'audit_uuid': 'audit_uuid',
                'limit': 'limit',
                'marker': 'marker',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = action.Action(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['action_plan_uuid'], sot.action_plan_uuid)
        self.assertEqual(FAKE['action_type'], sot.action_type)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
        self.assertEqual(FAKE['description'], sot.description)
        self.assertEqual(FAKE['input_parameters'], sot.input_parameters)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['parents'], sot.parents)
        self.assertEqual(FAKE['state'], sot.state)
        self.assertEqual(FAKE['status_message'], sot.status_message)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
