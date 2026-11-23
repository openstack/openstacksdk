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

import time

from openstack import exceptions
from openstack.tests.functional import base


class BaseResourceOptimizationTest(base.BaseFunctionalTest):
    min_microversion: str | None = None

    #: Action plan states from which the server allows deletion.
    _deletable_action_plan_states = (
        'SUCCEEDED',
        'RECOMMENDED',
        'FAILED',
        'SUPERSEDED',
        'CANCELLED',
    )

    def setUp(self):
        super().setUp()
        self.require_service(
            'resource-optimization', min_microversion=self.min_microversion
        )

    def _dummy_goal(self):
        """Return the dummy goal used by the functional tests."""
        conn = self.operator_cloud.resource_optimization
        goals = list(conn.goals())
        self.assertGreater(
            len(goals),
            0,
            'no goals found: is the Watcher decision engine running?',
        )
        goal = next((goal for goal in goals if goal.name == 'dummy'), None)
        self.assertIsNotNone(
            goal,
            'the dummy goal is not available: is the Watcher decision '
            'engine running?',
        )
        assert goal is not None
        return goal

    def create_audit(self, audit_type='ONESHOT'):
        """Create a safe audit with disabled automatic execution.

        The ``dummy`` goal and strategy only produce ``nop`` and
        ``sleep`` actions. A ``ONESHOT`` audit produces an action plan
        that can be inspected without touching real resources; ``EVENT``
        audits are not triggered automatically.

        :param audit_type: The type of audit to create, for example
            ``ONESHOT`` or ``EVENT``.
        :returns: The created audit.
        """
        conn = self.operator_cloud.resource_optimization
        audit = conn.create_audit(
            name=self.getUniqueString(),
            audit_type=audit_type,
            goal=self._dummy_goal().id,
            strategy='dummy',
            auto_trigger=False,
        )
        self.addCleanup(self._delete_audit, audit)
        return audit

    def create_action_plan(self):
        """Create a safe audit and wait for its action plan.

        The ``dummy`` goal and strategy only produce ``nop`` and
        ``sleep`` actions, so an action plan can be inspected without
        touching real resources. ``auto_trigger`` is disabled so the
        action plan stays in the ``RECOMMENDED`` state.

        :returns: A tuple of the created audit and action plan.
        """
        audit = self.create_audit()
        # Cleanups run in reverse order, so the action plan is deleted
        # before the audit.
        action_plan = self._wait_for_action_plan(audit)
        self.addCleanup(self._delete_action_plan, action_plan)
        return audit, action_plan

    def _wait_for_action_plan(self, audit):
        conn = self.operator_cloud.resource_optimization
        deadline = time.time() + 120
        while time.time() < deadline:
            action_plans = list(conn.action_plans(audit_uuid=audit.id))
            if action_plans:
                return action_plans[0]
            time.sleep(2)
        current = conn.get_audit(audit.id)
        self.fail(
            f'Watcher did not generate an action plan for audit '
            f'{audit.id} in state {current.state}'
        )

    def _delete_action_plan(self, action_plan):
        conn = self.operator_cloud.resource_optimization
        try:
            current = conn.get_action_plan(action_plan.id)
        except exceptions.NotFoundException:
            return
        if current.state not in self._deletable_action_plan_states:
            try:
                current = conn.cancel_action_plan(current.id)
            except exceptions.SDKException:
                # The action plan may have reached a terminal state
                # concurrently.
                current = conn.get_action_plan(action_plan.id)
            if current.state == 'CANCELLING':
                deadline = time.time() + 30
                while time.time() < deadline:
                    current = conn.get_action_plan(action_plan.id)
                    if current.state != 'CANCELLING':
                        break
                    time.sleep(1)
        if current.state in self._deletable_action_plan_states:
            conn.delete_action_plan(current.id)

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
