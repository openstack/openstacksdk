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

from openstack.resource_optimization.v1 import audit_template
from openstack.tests.unit import base

TEMPLATE_UUID = 'b4041d8c-85d7-4224-851d-649fe48b7196'
GOAL_UUID = '4690f8ba-18ff-45c1-99e9-159556d23810'
STRATEGY_UUID = '2cf86250-d309-4b81-818e-1537f3dba6e5'

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    'created_at': '2018-04-04T08:38:33.110432+00:00',
    'default_parameters': {'para1': 5.0},
    'deleted_at': None,
    'description': 'the second audit template',
    'goal_name': 'dummy',
    'goal_uuid': GOAL_UUID,
    'links': [
        {
            'rel': 'self',
            'href': (
                'http://controller:9322/v1/audit_templates/'
                'b4041d8c-85d7-4224-851d-649fe48b7196'
            ),
        },
        {
            'rel': 'bookmark',
            'href': (
                'http://controller:9322/audit_templates/'
                'b4041d8c-85d7-4224-851d-649fe48b7196'
            ),
        },
    ],
    'name': 'at2',
    'scope': [],
    'strategy_name': 'dummy',
    'strategy_uuid': STRATEGY_UUID,
    'updated_at': None,
    'uuid': TEMPLATE_UUID,
}


class TestAuditTemplate(base.TestCase):
    def test_basic(self):
        sot = audit_template.AuditTemplate()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('audit_templates', sot.resources_key)
        self.assertEqual('/audit_templates', sot.base_path)
        self.assertTrue(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertTrue(sot.allow_commit)
        self.assertTrue(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertTrue(sot.allow_patch)
        self.assertEqual('PATCH', sot.commit_opts.method)
        self.assertEqual('1.7', sot._max_microversion)
        self.assertDictEqual(
            {
                'goal': 'goal',
                'strategy': 'strategy',
                'limit': 'limit',
                'marker': 'marker',
                'sort_dir': 'sort_dir',
                'sort_key': 'sort_key',
            },
            sot._query_mapping._mapping,
        )

    def test_instantiate(self):
        sot = audit_template.AuditTemplate(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['default_parameters'], sot.default_parameters)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
        self.assertEqual(FAKE['description'], sot.description)
        self.assertEqual(FAKE['goal_name'], sot.goal_name)
        self.assertEqual(FAKE['goal_uuid'], sot.goal_uuid)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['scope'], sot.scope)
        self.assertEqual(FAKE['strategy_name'], sot.strategy_name)
        self.assertEqual(FAKE['strategy_uuid'], sot.strategy_uuid)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
        # The write-only relationship selectors are not part of a
        # server response.
        self.assertIsNone(sot.goal)
        self.assertIsNone(sot.strategy)
