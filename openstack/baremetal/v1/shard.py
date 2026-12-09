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

from openstack.baremetal.v1 import _common
from openstack import resource


class Shard(resource.Resource):
    resources_key = 'shards'
    base_path = '/shards'

    # capabilities
    allow_create = False
    allow_fetch = False
    allow_commit = False
    allow_delete = False
    allow_list = True
    allow_patch = False

    # The shards endpoint accepts no query parameters and is not paginated.
    _query_mapping = resource.QueryParameters(
        include_pagination_defaults=False
    )

    # Shards were introduced in API microversion 1.82.
    _min_microversion = _common.SHARDS_VERSION
    _max_microversion = _common.SHARDS_VERSION

    #: The name of the shard. Nodes without a shard are reported under the
    #: name ``None``.
    name = resource.Body('name', alternate_id=True)
    #: The number of nodes in the shard.
    count = resource.Body('count', type=int)
