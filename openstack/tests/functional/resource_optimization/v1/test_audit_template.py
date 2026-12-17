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

from openstack import exceptions
from openstack.resource_optimization.v1 import audit_template
from openstack.tests.functional.resource_optimization.v1 import base


class TestAuditTemplate(base.BaseResourceOptimizationTest):
    def setUp(self):
        super().setUp()
        # Audit templates are created against a goal. Goals are
        # provided by the Watcher deployment itself and are synchronized
        # by the decision engine, so any working installation exposes
        # several and the update below can switch to another one.
        goals = list(self.operator_cloud.resource_optimization.goals())
        self.assertGreater(
            len(goals),
            0,
            'no goals found: is the Watcher decision engine running?',
        )
        self.goal = goals[0]
        other_goals = [goal for goal in goals if goal.id != self.goal.id]
        self.assertGreater(
            len(other_goals),
            0,
            'need at least two goals to test updating an audit template',
        )
        self.updated_goal = other_goals[0]

    def _delete_audit_template(self, audit_template):
        self.operator_cloud.resource_optimization.delete_audit_template(
            audit_template
        )
        self.assertRaises(
            exceptions.NotFoundException,
            self.operator_cloud.resource_optimization.get_audit_template,
            audit_template.id,
        )

    def test_audit_template(self):
        conn = self.operator_cloud.resource_optimization
        name = self.getUniqueString()

        created = conn.create_audit_template(
            name=name,
            goal=self.goal.id,
            description='functional test audit template',
        )
        self.addCleanup(self._delete_audit_template, created)

        self.assertIsInstance(created, audit_template.AuditTemplate)
        self.assertEqual(name, created.name)
        self.assertEqual(self.goal.id, created.goal_uuid)
        self.assertEqual(self.goal.name, created.goal_name)

        found = conn.get_audit_template(created.id)
        self.assertEqual(created.id, found.id)
        self.assertEqual(name, found.name)

        found_by_name = conn.get_audit_template(name)
        self.assertEqual(created.id, found_by_name.id)

        templates = list(conn.audit_templates())
        self.assertIn(created.id, [t.id for t in templates])

        detailed = list(conn.audit_templates(details=True))
        self.assertIn(created.id, [t.id for t in detailed])

        filtered = list(conn.audit_templates(goal=self.goal.id))
        self.assertIn(created.id, [t.id for t in filtered])

        strategies = list(conn.strategies(goal=self.updated_goal.id))
        self.assertGreater(
            len(strategies),
            0,
            'no strategies found for the updated goal',
        )
        updated_strategy = strategies[0]

        updated = conn.update_audit_template(
            created.id,
            description='updated description',
            goal=self.updated_goal.name,
            strategy=updated_strategy.name,
        )
        self.assertEqual('updated description', updated.description)
        self.assertEqual(self.updated_goal.id, updated.goal_uuid)
        self.assertEqual(self.updated_goal.name, updated.goal_name)
        self.assertEqual(updated_strategy.id, updated.strategy_uuid)
        self.assertEqual(updated_strategy.name, updated.strategy_name)

        found = conn.get_audit_template(created.id)
        self.assertEqual('updated description', found.description)
        self.assertEqual(self.updated_goal.id, found.goal_uuid)
        self.assertEqual(self.updated_goal.name, found.goal_name)
        self.assertEqual(updated_strategy.id, found.strategy_uuid)
        self.assertEqual(updated_strategy.name, found.strategy_name)
