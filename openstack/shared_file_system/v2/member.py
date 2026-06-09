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

from openstack import resource


class Member(resource.Resource):
    resources_key = 'share_group_snapshot_members'
    base_path = '/share-group-snapshots/%(group_snapshot_id)s/members'

    # capabilities
    allow_list = True

    _min_microversion = '2.55'

    _query_mapping = resource.QueryParameters('limit', 'offset')

    #: The ID of the share group snapshot, used in the URI.
    group_snapshot_id = resource.URI('group_snapshot_id', type=str)

    #: The date and time when the member was created.
    created_at = resource.Body('created_at', type=str)
    #: The ID of the project that owns the member.
    project_id = resource.Body('project_id', type=str)
    #: The UUID of the share group snapshot.
    share_group_snapshot_id = resource.Body(
        'share_group_snapshot_id', type=str
    )
    #: The UUID of the source share that was used to create the snapshot.
    share_id = resource.Body('share_id', type=str)
    #: The file system protocol of the share snapshot.
    share_protocol = resource.Body('share_protocol', type=str)
    #: The size of the share snapshot, in GiB.
    size = resource.Body('size', type=int)
