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

from openstack.shared_file_system.v2 import member
from openstack.tests.unit import base

GROUP_SNAPSHOT_ID = '38152b6d-e1b5-465f-91bc-20bca4676a2a'
EXAMPLE: dict[str, Any] = {
    'id': '9cd5a59f-4d22-496f-8b1a-ea4860c24d39',
    'created_at': '2021-10-24T19:36:49.555325',
    'size': 1,
    'share_protocol': 'NFS',
    'project_id': '7343d2f7770b4eb6a7bc33f44dcee1e0',
    'share_group_snapshot_id': GROUP_SNAPSHOT_ID,
    'share_id': 'fb41512f-7c49-4304-afb1-66573c7feb14',
}


class TestMember(base.TestCase):
    def test_basic(self):
        sot = member.Member()
        self.assertEqual('share_group_snapshot_members', sot.resources_key)
        self.assertEqual(
            '/share-group-snapshots/%(group_snapshot_id)s/members',
            sot.base_path,
        )
        self.assertTrue(sot.allow_list)
        self.assertFalse(sot.allow_create)
        self.assertFalse(sot.allow_fetch)
        self.assertFalse(sot.allow_commit)
        self.assertFalse(sot.allow_delete)
        self.assertFalse(sot.allow_head)
        self.assertEqual('2.55', sot._min_microversion)

        self.assertDictEqual(
            {'limit': 'limit', 'marker': 'marker', 'offset': 'offset'},
            sot._query_mapping._mapping,
        )

    def test_make_member(self):
        sot = member.Member(group_snapshot_id=GROUP_SNAPSHOT_ID, **EXAMPLE)
        self.assertEqual(GROUP_SNAPSHOT_ID, sot.group_snapshot_id)
        self.assertEqual(EXAMPLE['id'], sot.id)
        self.assertEqual(EXAMPLE['created_at'], sot.created_at)
        self.assertEqual(EXAMPLE['size'], sot.size)
        self.assertEqual(EXAMPLE['share_protocol'], sot.share_protocol)
        self.assertEqual(EXAMPLE['project_id'], sot.project_id)
        self.assertEqual(
            EXAMPLE['share_group_snapshot_id'], sot.share_group_snapshot_id
        )
        self.assertEqual(EXAMPLE['share_id'], sot.share_id)
