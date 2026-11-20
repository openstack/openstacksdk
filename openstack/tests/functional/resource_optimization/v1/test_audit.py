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
from openstack.resource_optimization.v1 import audit
from openstack.tests.functional.resource_optimization.v1 import base


class TestAudit(base.BaseResourceOptimizationTest):
    def setUp(self):
        super().setUp()
        conn = self.operator_cloud.resource_optimization
        goals = list(conn.goals())
        self.assertGreater(
            len(goals),
            0,
            'no goals found: is the Watcher decision engine running?',
        )
        self.goal = goals[0]
        # An audit needs either a goal or an audit template. Use a
        # dedicated template so the audit inherits all of its settings.
        self.template = conn.create_audit_template(
            name=self.getUniqueString(),
            goal=self.goal.id,
        )
        self.addCleanup(self._delete_audit_template, self.template)

    def _delete_audit_template(self, template):
        self.operator_cloud.resource_optimization.delete_audit_template(
            template
        )

    def _delete_audit(self, audit):
        conn = self.operator_cloud.resource_optimization
        try:
            current = conn.get_audit(audit.id)
        except exceptions.NotFoundException:
            return
        if current.state not in ('SUCCEEDED', 'FAILED', 'CANCELLED'):
            try:
                current = conn.update_audit(current.id, state='CANCELLED')
            except exceptions.SDKException:
                # The audit may have reached a terminal state
                # concurrently.
                current = conn.get_audit(audit.id)
        if current.state in ('SUCCEEDED', 'FAILED', 'CANCELLED'):
            conn.delete_audit(current.id)

    def test_audit(self):
        conn = self.operator_cloud.resource_optimization
        name = self.getUniqueString()

        created = conn.create_audit(
            audit_template_uuid=self.template.id,
            audit_type='ONESHOT',
            name=name,
        )
        self.addCleanup(self._delete_audit, created)

        # Cancel immediately so the decision engine does not move the
        # audit out of a state that can be cancelled while this test
        # checks the read and update operations below.
        cancelled = conn.update_audit(created.id, state='CANCELLED')
        self.assertEqual('CANCELLED', cancelled.state)

        self.assertIsInstance(created, audit.Audit)
        self.assertEqual(name, created.name)
        self.assertEqual('ONESHOT', created.audit_type)
        self.assertEqual(self.goal.id, created.goal_uuid)

        found = conn.get_audit(created.id)
        self.assertEqual(created.id, found.id)
        self.assertEqual(name, found.name)

        found_by_name = conn.get_audit(name)
        self.assertEqual(created.id, found_by_name.id)

        audits = list(conn.audits())
        self.assertIn(created.id, [a.id for a in audits])

        detailed = list(conn.audits(details=True))
        self.assertIn(created.id, [a.id for a in detailed])

        filtered = list(conn.audits(goal=self.goal.id))
        self.assertIn(created.id, [a.id for a in filtered])

        new_name = self.getUniqueString()
        updated = conn.update_audit(created.id, name=new_name)
        self.assertEqual(new_name, updated.name)
        self.assertEqual(new_name, conn.get_audit(created.id).name)

        conn.delete_audit(created.id)
        self.assertRaises(
            exceptions.NotFoundException, conn.get_audit, created.id
        )
