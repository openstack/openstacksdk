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
from openstack.resource_optimization.v1 import goal
from openstack.resource_optimization.v1 import scoring_engine
from openstack.resource_optimization.v1 import service
from openstack.resource_optimization.v1 import strategy
from openstack.tests.unit import test_proxy_base as test_proxy_base


class TestResourceOptimizationProxy(test_proxy_base.TestProxyBase):
    def setUp(self):
        super().setUp()
        self.proxy = _proxy.Proxy(self.session)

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
