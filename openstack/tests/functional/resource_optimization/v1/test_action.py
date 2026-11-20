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

from openstack.resource_optimization.v1 import action
from openstack.tests.functional.resource_optimization.v1 import base


class TestAction(base.BaseResourceOptimizationTest):
    min_microversion = '1.5'

    def setUp(self):
        super().setUp()
        self.audit, self.action_plan = self.create_action_plan()

    def test_action(self):
        conn = self.operator_cloud.resource_optimization

        actions = list(conn.actions(action_plan_uuid=self.action_plan.id))
        self.assertGreater(
            len(actions),
            0,
            'the dummy strategy did not generate any actions',
        )
        first = actions[0]
        self.assertIsInstance(first, action.Action)
        self.assertEqual(self.action_plan.id, first.action_plan_uuid)

        detailed = list(
            conn.actions(details=True, action_plan_uuid=self.action_plan.id)
        )
        self.assertIn(first.id, [item.id for item in detailed])

        found = conn.get_action(first.id)
        self.assertEqual(first.id, found.id)
        self.assertEqual(first.action_plan_uuid, found.action_plan_uuid)

        filtered = list(conn.actions(audit_uuid=self.audit.id))
        self.assertIn(first.id, [item.id for item in filtered])

        pending = next(
            (item for item in actions if item.state == 'PENDING'),
            None,
        )
        self.assertIsNotNone(
            pending,
            'the dummy strategy did not produce a pending action',
        )
        assert pending is not None

        updated = conn.skip_action(pending.id)
        self.assertEqual('SKIPPED', updated.state)
        self.assertIn('Action skipped by user.', updated.status_message)
        self.assertEqual('SKIPPED', conn.get_action(pending.id).state)

        updated = conn.update_action_status_message(
            pending.id, 'functional test'
        )
        self.assertIn('functional test', updated.status_message)
