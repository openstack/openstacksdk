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

import requests

from openstack import exceptions
from openstack.resource_optimization.v1 import _proxy
from openstack.resource_optimization.v1 import action
from openstack.resource_optimization.v1 import action_plan
from openstack.resource_optimization.v1 import audit
from openstack.resource_optimization.v1 import audit_template
from openstack.resource_optimization.v1 import data_model
from openstack.resource_optimization.v1 import goal
from openstack.resource_optimization.v1 import scoring_engine
from openstack.resource_optimization.v1 import service
from openstack.resource_optimization.v1 import strategy
from openstack.tests.unit import test_proxy_base as test_proxy_base
from openstack import utils

AUDIT_UUID = '65a5da84-5819-4aea-8278-a28d2b489028'


class TestResourceOptimizationProxy(test_proxy_base.TestProxyBase):
    def setUp(self):
        super().setUp()
        self.proxy = _proxy.Proxy(self.session)

    # ====== Audits ======

    def test_audits(self):
        self.verify_list(
            self.proxy.audits,
            audit.Audit,
            method_kwargs={'goal': 'dummy'},
            expected_kwargs={'goal': 'dummy', 'details': False},
        )

    def test_audits_detailed(self):
        self.verify_list(
            self.proxy.audits, audit.Audit, method_kwargs={'details': True}
        )

    def test_get_audit(self):
        self.verify_get(self.proxy.get_audit, audit.Audit)

    def test_create_audit(self):
        self.verify_create(self.proxy.create_audit, audit.Audit)

    def test_update_audit(self):
        self.verify_update(self.proxy.update_audit, audit.Audit)

    def test_delete_audit(self):
        self.verify_delete(self.proxy.delete_audit, audit.Audit)

    # ====== Audit templates ======

    def test_audit_templates(self):
        self.verify_list(
            self.proxy.audit_templates,
            audit_template.AuditTemplate,
            method_kwargs={'strategy': 'dummy'},
            expected_kwargs={'strategy': 'dummy', 'details': False},
        )

    def test_audit_templates_detailed(self):
        self.verify_list(
            self.proxy.audit_templates,
            audit_template.AuditTemplate,
            method_kwargs={'details': True},
        )

    def test_get_audit_template(self):
        self.verify_get(
            self.proxy.get_audit_template, audit_template.AuditTemplate
        )

    def test_create_audit_template(self):
        self.verify_create(
            self.proxy.create_audit_template, audit_template.AuditTemplate
        )

    def test_update_audit_template(self):
        self.verify_update(
            self.proxy.update_audit_template, audit_template.AuditTemplate
        )

    def test_delete_audit_template(self):
        self.verify_delete(
            self.proxy.delete_audit_template, audit_template.AuditTemplate
        )

    # ====== Action plans ======

    def test_action_plans(self):
        self.verify_list(
            self.proxy.action_plans,
            action_plan.ActionPlan,
            method_kwargs={'strategy': 'dummy'},
            expected_kwargs={'strategy': 'dummy', 'details': False},
        )

    def test_action_plans_detailed(self):
        self.verify_list(
            self.proxy.action_plans,
            action_plan.ActionPlan,
            method_kwargs={'details': True},
        )

    def test_get_action_plan(self):
        self.verify_get(self.proxy.get_action_plan, action_plan.ActionPlan)

    def test_delete_action_plan(self):
        self.verify_delete(
            self.proxy.delete_action_plan, action_plan.ActionPlan
        )

    def test_start_action_plan(self):
        res = mock.Mock(spec=action_plan.ActionPlan)
        with mock.patch.object(
            self.proxy, '_get_resource', return_value=res
        ) as mock_get:
            result = self.proxy.start_action_plan('ACTION_PLAN_UUID')

        mock_get.assert_called_once_with(
            action_plan.ActionPlan, 'ACTION_PLAN_UUID'
        )
        res.start.assert_called_once_with(self.proxy)
        self.assertIs(res.start.return_value, result)

    def test_cancel_action_plan(self):
        for state, target_state in (
            ('ONGOING', 'CANCELLING'),
            ('RECOMMENDED', 'CANCELLED'),
            ('PENDING', 'CANCELLED'),
        ):
            with self.subTest(state=state):
                current = action_plan.ActionPlan(
                    id='ACTION_PLAN_UUID', state=state
                )
                with mock.patch.object(
                    self.proxy, '_get', return_value=current
                ) as mock_get:
                    with mock.patch.object(
                        self.proxy, '_patch', return_value='result'
                    ) as mock_patch:
                        result = self.proxy.cancel_action_plan(
                            'ACTION_PLAN_UUID'
                        )

                mock_get.assert_called_once_with(
                    action_plan.ActionPlan, 'ACTION_PLAN_UUID'
                )
                mock_patch.assert_called_once_with(
                    action_plan.ActionPlan,
                    current,
                    [
                        {
                            'op': 'replace',
                            'path': '/state',
                            'value': target_state,
                        }
                    ],
                )
                self.assertEqual('result', result)

    # ====== Actions ======

    def test_actions(self):
        self.verify_list(
            self.proxy.actions,
            action.Action,
            method_kwargs={'action_plan_uuid': 'PLAN_UUID'},
            expected_kwargs={
                'action_plan_uuid': 'PLAN_UUID',
                'details': False,
            },
        )

    def test_actions_detailed(self):
        self.verify_list(
            self.proxy.actions, action.Action, method_kwargs={'details': True}
        )

    def test_get_action(self):
        self.verify_get(self.proxy.get_action, action.Action)

    def test_skip_action(self):
        res = mock.Mock()
        with mock.patch.object(
            self.proxy, '_get_resource', return_value=res
        ) as mock_get:
            with mock.patch.object(
                utils, 'select_microversion', return_value='1.5'
            ) as mock_select:
                result = self.proxy.skip_action('ACTION_UUID')

        mock_select.assert_called_once_with(self.proxy, minimum='1.5')
        mock_get.assert_called_once_with(action.Action, 'ACTION_UUID')
        res.patch.assert_called_once_with(
            self.proxy,
            [{'op': 'replace', 'path': '/state', 'value': 'SKIPPED'}],
            microversion='1.5',
        )
        self.assertIs(res.patch.return_value, result)

    def test_skip_action_with_status_message(self):
        res = mock.Mock()
        with mock.patch.object(
            self.proxy, '_get_resource', return_value=res
        ) as mock_get:
            with mock.patch.object(
                utils, 'select_microversion', return_value='1.5'
            ) as mock_select:
                result = self.proxy.skip_action(
                    'ACTION_UUID', status_message='maintenance'
                )

        mock_select.assert_called_once_with(self.proxy, minimum='1.5')
        mock_get.assert_called_once_with(action.Action, 'ACTION_UUID')
        res.patch.assert_called_once_with(
            self.proxy,
            [
                {'op': 'replace', 'path': '/state', 'value': 'SKIPPED'},
                {
                    'op': 'replace',
                    'path': '/status_message',
                    'value': 'maintenance',
                },
            ],
            microversion='1.5',
        )
        self.assertIs(res.patch.return_value, result)

    def test_update_action_status_message(self):
        res = mock.Mock()
        with mock.patch.object(
            self.proxy, '_get_resource', return_value=res
        ) as mock_get:
            with mock.patch.object(
                utils, 'select_microversion', return_value='1.5'
            ) as mock_select:
                result = self.proxy.update_action_status_message(
                    'ACTION_UUID', 'maintenance'
                )

        mock_select.assert_called_once_with(self.proxy, minimum='1.5')
        mock_get.assert_called_once_with(action.Action, 'ACTION_UUID')
        res.patch.assert_called_once_with(
            self.proxy,
            [
                {
                    'op': 'replace',
                    'path': '/status_message',
                    'value': 'maintenance',
                }
            ],
            microversion='1.5',
        )
        self.assertIs(res.patch.return_value, result)

    # ====== Goals ======

    def test_goals(self):
        self.verify_list(
            self.proxy.goals,
            goal.Goal,
            method_kwargs={'limit': 2},
            expected_kwargs={'limit': 2, 'details': False},
        )

    def test_goals_detailed(self):
        self.verify_list(
            self.proxy.goals, goal.Goal, method_kwargs={'details': True}
        )

    def test_get_goal(self):
        self.verify_get(self.proxy.get_goal, goal.Goal)

    # ====== Strategies ======

    def test_strategies(self):
        self.verify_list(
            self.proxy.strategies,
            strategy.Strategy,
            method_kwargs={'goal': 'dummy'},
            expected_kwargs={'goal': 'dummy', 'details': False},
        )

    def test_strategies_detailed(self):
        self.verify_list(
            self.proxy.strategies,
            strategy.Strategy,
            method_kwargs={'details': True},
        )

    def test_get_strategy(self):
        self.verify_get(self.proxy.get_strategy, strategy.Strategy)

    def test_strategy_states(self):
        parent = strategy.Strategy(id='STRATEGY_UUID')
        response = mock.Mock(status_code=200)
        response.json.return_value = [
            {'type': 'Datasource', 'state': 'gnocchi: available'},
            {'type': 'Name', 'state': 'dummy'},
        ]
        with mock.patch.object(
            self.proxy, 'get', return_value=response
        ) as mock_get:
            datasource, name = self.proxy.strategy_states(parent)
            mock_get.assert_called_once_with(
                '/strategies/STRATEGY_UUID/state',
                microversion=None,
                params={},
                headers={'Accept': 'application/json'},
            )

        self.assertIsInstance(datasource, strategy.StrategyState)
        self.assertEqual(parent.id, datasource.strategy_id)
        self.assertEqual('Datasource', datasource.type)
        self.assertEqual('gnocchi: available', datasource.state)
        self.assertEqual('Name', name.type)
        self.assertEqual('dummy', name.state)

    def test_strategy_states_not_found(self):
        response = requests.Response()
        response.status_code = 404
        with mock.patch.object(self.proxy, 'get', return_value=response):
            with self.assertRaises(exceptions.NotFoundException):
                list(self.proxy.strategy_states('missing-strategy'))

    # ====== Scoring engines ======

    def test_scoring_engines(self):
        self.verify_list(
            self.proxy.scoring_engines,
            scoring_engine.ScoringEngine,
            method_kwargs={'limit': 2},
            expected_kwargs={'limit': 2, 'details': False},
        )

    def test_scoring_engines_detailed(self):
        self.verify_list(
            self.proxy.scoring_engines,
            scoring_engine.ScoringEngine,
            method_kwargs={'details': True},
        )

    def test_get_scoring_engine(self):
        self.verify_get(
            self.proxy.get_scoring_engine, scoring_engine.ScoringEngine
        )

    # ====== Services ======

    def test_services(self):
        self.verify_list(
            self.proxy.services,
            service.Service,
            method_kwargs={'limit': 2},
            expected_kwargs={'limit': 2, 'details': False},
        )

    def test_services_detailed(self):
        self.verify_list(
            self.proxy.services,
            service.Service,
            method_kwargs={'details': True},
        )

    def test_get_service(self):
        self.verify_get(self.proxy.get_service, service.Service)

    # ====== Data model ======

    def test_get_data_model(self):
        self.verify_get(
            self.proxy.get_data_model,
            data_model.DataModel,
            method_args=[],
            expected_kwargs={
                'requires_id': False,
                'data_model_type': 'compute',
            },
        )

    # ====== Webhooks ======

    def test_trigger_audit(self):
        res = mock.Mock(spec=audit.Audit)
        with mock.patch.object(
            self.proxy, '_get_resource', return_value=res
        ) as mock_get:
            result = self.proxy.trigger_audit(AUDIT_UUID)

        mock_get.assert_called_once_with(audit.Audit, AUDIT_UUID)
        res.trigger.assert_called_once_with(self.proxy)
        self.assertIsNone(result)
