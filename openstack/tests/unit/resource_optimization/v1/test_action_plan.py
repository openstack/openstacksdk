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

from openstack.resource_optimization.v1 import action_plan
from openstack.tests.unit import base

ACTION_PLAN_UUID = '4cbc4ede-0d25-481b-b86e-998dbbd4f8bf'
AUDIT_UUID = '7d100b05-0a86-491f-98a7-f93da19b272a'
STRATEGY_UUID = '7dae0eea-9df7-42b8-bb3e-313958ff2242'

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    'audit_uuid': AUDIT_UUID,
    'created_at': '2018-04-10T11:59:52.640067+00:00',
    'deleted_at': None,
    'efficacy_indicators': [],
    'global_efficacy': [],
    'hostname': 'controller',
    'links': [
        {
            'rel': 'self',
            'href': (
                'http://controller:9322/v1/action_plans/'
                '4cbc4ede-0d25-481b-b86e-998dbbd4f8bf'
            ),
        },
        {
            'rel': 'bookmark',
            'href': (
                'http://controller:9322/action_plans/'
                '4cbc4ede-0d25-481b-b86e-998dbbd4f8bf'
            ),
        },
    ],
    'state': 'ONGOING',
    'status_message': None,
    'strategy_name': 'dummy_with_resize',
    'strategy_uuid': STRATEGY_UUID,
    'updated_at': '2018-04-10T11:59:52.640067+00:00',
    'uuid': ACTION_PLAN_UUID,
}


class TestActionPlan(base.TestCase):
    def test_basic(self):
        sot = action_plan.ActionPlan()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('action_plans', sot.resources_key)
        self.assertEqual('/action_plans', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertTrue(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertTrue(sot.allow_patch)
        self.assertEqual('1.5', sot._max_microversion)
        self.assertDictEqual(
            {
                'audit_uuid': 'audit_uuid',
                'strategy': 'strategy',
                'limit': 'limit',
                'marker': 'marker',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = action_plan.ActionPlan(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['audit_uuid'], sot.audit_uuid)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
        self.assertEqual(FAKE['efficacy_indicators'], sot.efficacy_indicators)
        self.assertEqual(FAKE['global_efficacy'], sot.global_efficacy)
        self.assertEqual(FAKE['hostname'], sot.hostname)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['state'], sot.state)
        self.assertEqual(FAKE['status_message'], sot.status_message)
        self.assertEqual(FAKE['strategy_name'], sot.strategy_name)
        self.assertEqual(FAKE['strategy_uuid'], sot.strategy_uuid)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
