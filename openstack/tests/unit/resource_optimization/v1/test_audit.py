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
from unittest import mock

from openstack.resource_optimization.v1 import audit
from openstack.tests.unit import base

AUDIT_UUID = '65a5da84-5819-4aea-8278-a28d2b489028'

# NOTE: Sample data from the Watcher api-ref documentation
FAKE: dict[str, Any] = {
    'audit_type': 'CONTINUOUS',
    'auto_trigger': False,
    'created_at': '2018-04-06T07:27:27.820460+00:00',
    'deleted_at': None,
    'end_time': None,
    'force': False,
    'goal_name': 'workload_balancing',
    'goal_uuid': 'e1a5a45b-f251-47cf-9c5f-fa1e66e1286a',
    'hostname': 'controller',
    'interval': '*/2 * * * *',
    'links': [
        {
            'rel': 'self',
            'href': (
                'http://controller:9322/v1/audits/'
                '65a5da84-5819-4aea-8278-a28d2b489028'
            ),
        },
        {
            'rel': 'bookmark',
            'href': (
                'http://controller:9322/audits/'
                '65a5da84-5819-4aea-8278-a28d2b489028'
            ),
        },
    ],
    'name': 'test_audit',
    'next_run_time': '2018-04-06T11:56:00',
    'parameters': {'metrics': ['cpu_util']},
    'scope': [],
    'start_time': None,
    'state': 'ONGOING',
    'status_message': None,
    'strategy_name': 'workload_stabilization',
    'strategy_uuid': '6b3b3902-8508-4cb0-bb85-67f32866b086',
    'updated_at': '2018-04-06T11:54:01.266447+00:00',
    'uuid': AUDIT_UUID,
}


class TestAudit(base.TestCase):
    def test_basic(self):
        sot = audit.Audit()
        self.assertIsNone(sot.resource_key)
        self.assertEqual('audits', sot.resources_key)
        self.assertEqual('/audits', sot.base_path)
        self.assertTrue(sot.allow_create)
        self.assertTrue(sot.allow_fetch)
        self.assertTrue(sot.allow_commit)
        self.assertTrue(sot.allow_delete)
        self.assertTrue(sot.allow_list)
        self.assertTrue(sot.allow_patch)
        self.assertEqual('PATCH', sot.commit_opts.method)
        self.assertEqual('1.5', sot._max_microversion)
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
        sot = audit.Audit(**FAKE)

        self.assertEqual(FAKE['uuid'], sot.id)
        self.assertEqual(FAKE['audit_type'], sot.audit_type)
        self.assertEqual(FAKE['auto_trigger'], sot.auto_trigger)
        self.assertEqual(FAKE['created_at'], sot.created_at)
        self.assertEqual(FAKE['deleted_at'], sot.deleted_at)
        self.assertEqual(FAKE['end_time'], sot.end_time)
        self.assertEqual(FAKE['force'], sot.force)
        self.assertEqual(FAKE['goal_name'], sot.goal_name)
        self.assertEqual(FAKE['goal_uuid'], sot.goal_uuid)
        self.assertEqual(FAKE['hostname'], sot.hostname)
        self.assertEqual(FAKE['interval'], sot.interval)
        self.assertEqual(FAKE['links'], sot.links)
        self.assertEqual(FAKE['name'], sot.name)
        self.assertEqual(FAKE['next_run_time'], sot.next_run_time)
        self.assertEqual(FAKE['parameters'], sot.parameters)
        self.assertEqual(FAKE['scope'], sot.scope)
        self.assertEqual(FAKE['start_time'], sot.start_time)
        self.assertEqual(FAKE['state'], sot.state)
        self.assertEqual(FAKE['status_message'], sot.status_message)
        self.assertEqual(FAKE['strategy_name'], sot.strategy_name)
        self.assertEqual(FAKE['strategy_uuid'], sot.strategy_uuid)
        self.assertEqual(FAKE['updated_at'], sot.updated_at)
        # The create-only relationship selectors are not part of a
        # server response.
        self.assertIsNone(sot.audit_template_uuid)
        self.assertIsNone(sot.goal)
        self.assertIsNone(sot.strategy)

    def test_transform_create_request_omits_scope(self):
        request = mock.Mock()
        request.body = {
            'goal': 'workload_balancing',
            'audit_type': 'ONESHOT',
            'scope': [{'compute': []}],
        }

        result = audit.Audit._transform_create_request(
            mock.Mock(), request, microversion=None
        )

        self.assertIs(request, result)
        self.assertEqual(
            {
                'goal': 'workload_balancing',
                'audit_type': 'ONESHOT',
            },
            request.body,
        )
