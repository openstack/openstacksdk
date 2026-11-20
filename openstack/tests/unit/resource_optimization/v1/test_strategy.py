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

from openstack.resource_optimization.v1 import strategy
from openstack.tests.unit import base

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    "display_name": "Dummy strategy",
    "goal_name": "dummy",
    "goal_uuid": "4690f8ba-18ff-45c1-99e9-159556d23810",
    "links": [
        {
            "rel": "self",
            "href": (
                "http://controller:9322/v1/strategies/"
                "e311727b-b9b3-43ef-a5f7-8bd7ea80df25"
            ),
        },
        {
            "rel": "bookmark",
            "href": (
                "http://controller:9322/strategies/"
                "e311727b-b9b3-43ef-a5f7-8bd7ea80df25"
            ),
        },
    ],
    "name": "dummy",
    "parameters_spec": {
        "properties": {
            "para1": {
                "default": 3.2,
                "description": "number parameter example",
                "maximum": 10.2,
                "minimum": 1.0,
                "type": "number",
            },
            "para2": {
                "default": "hello",
                "description": "string parameter example",
                "type": "string",
            },
        }
    },
    "uuid": "e311727b-b9b3-43ef-a5f7-8bd7ea80df25",
}


class TestStrategy(base.TestCase):
    def test_basic(self):
        sot = strategy.Strategy()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('strategies', sot.resources_key)
        self.assertEqual('/strategies', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertDictEqual(
            {
                'goal': 'goal',
                'limit': 'limit',
                'marker': 'marker',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )
        # All strategy fields are available since API version 1.0, so
        # strategies are requested without a microversion.
        self.assertIsNone(sot._max_microversion)

    def test_instantiate(self):
        sot = strategy.Strategy(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['display_name'], sot.display_name)
        self.assertEqual(FAKE['goal_uuid'], sot.goal_uuid)
        self.assertEqual(FAKE['goal_name'], sot.goal_name)
        self.assertEqual(FAKE['parameters_spec'], sot.parameters_spec)
        self.assertEqual(FAKE['links'], sot.links)


class TestStrategyState(base.TestCase):
    def test_basic(self):
        sot = strategy.StrategyState()
        self.assertEqual('/strategies/%(strategy_id)s/state', sot.base_path)
        self.assertFalse(sot.allow_create)
        self.assertFalse(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertTrue(sot.allow_list)

    def test_instantiate(self):
        sot = strategy.StrategyState(
            type='Metrics',
            state=[{'cpu_util': 'available'}],
            mandatory=False,
            comment='',
        )

        self.assertEqual('Metrics', sot.type)
        self.assertEqual([{'cpu_util': 'available'}], sot.state)
        self.assertIs(False, sot.mandatory)
        self.assertEqual('', sot.comment)
