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
from openstack.resource_optimization.v1 import _common


class Service(_common.Resource):
    """A Watcher service.

    A running watcher process, such as the decision engine or the
    applier, registered in the database.
    """

    resource_key = None
    resources_key = 'services'
    base_path = '/services'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True

    _query_mapping = resource.QueryParameters(include_sorting_defaults=True)

    #: The timestamp when this service was created.
    created_at = resource.Body('created_at')
    #: The timestamp when this service was soft deleted.
    deleted_at = resource.Body('deleted_at')
    #: The host this service runs on.
    host = resource.Body('host')
    #: The ID of this service, used as the pagination marker.
    id = resource.Body('id')
    #: The timestamp when this service was last seen up, only included
    #: in detailed listings.
    last_seen_up = resource.Body('last_seen_up')
    #: A list containing self and bookmark links.
    links = resource.Body('links')
    #: The name of this service, for example ``watcher-applier``.
    name = resource.Body('name')
    #: The status of this service, ``ACTIVE`` or ``FAILED``, derived by
    #: the server from the time it was last seen up.
    status = resource.Body('status')
    #: The timestamp when this service was last updated.
    updated_at = resource.Body('updated_at')
