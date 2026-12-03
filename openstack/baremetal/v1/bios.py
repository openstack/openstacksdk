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

import requests

from openstack.baremetal.v1 import _common
from openstack import resource


class BiosSetting(resource.Resource):
    resources_key = 'bios'
    base_path = '/nodes/%(node_id)s/bios'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = True
    allow_patch = False

    _query_mapping = resource.QueryParameters(
        'detail',
        fields={'format': 'csv'},
    )

    # BIOS settings were introduced in API microversion 1.40.
    # The registry fields, detail and fields query parameters were added in
    # 1.74.
    _min_microversion = _common.BIOS_VERSION
    _max_microversion = _common.BIOS_REGISTRY_VERSION

    #: The ID of the node this setting belongs to.
    node_id = resource.URI('node_id')

    #: The values that may be assigned to the setting, for ``enumeration``
    #: settings. Added in API microversion 1.74.
    allowable_values = resource.Body('allowable_values', type=list)
    #: The type of the setting, e.g. ``enumeration``, ``string``, ``integer``
    #: or ``boolean``. Added in API microversion 1.74.
    attribute_type = resource.Body('attribute_type')
    #: Timestamp at which the setting was created.
    created_at = resource.Body('created_at')
    #: Whether the setting is read-only. Added in API microversion 1.74.
    is_read_only = resource.Body('read_only', type=bool)
    #: Whether changing the setting requires a system reset. Added in API
    #: microversion 1.74.
    is_reset_required = resource.Body('reset_required', type=bool)
    #: Whether the value of the setting must be unique to this node. Added in
    #: API microversion 1.74.
    is_unique = resource.Body('unique', type=bool)
    #: A list of relative links, including the self and bookmark links.
    links = resource.Body('links', type=list)
    #: The lowest value allowed for ``integer`` settings. Added in API
    #: microversion 1.74.
    lower_bound = resource.Body('lower_bound', type=int)
    #: The longest value allowed for ``string`` settings. Added in API
    #: microversion 1.74.
    max_length = resource.Body('max_length', type=int)
    #: The shortest value allowed for ``string`` settings. Added in API
    #: microversion 1.74.
    min_length = resource.Body('min_length', type=int)
    #: The name of the setting.
    name = resource.Body('name', alternate_id=True)
    #: Timestamp at which the setting was last updated.
    updated_at = resource.Body('updated_at')
    #: The highest value allowed for ``integer`` settings. Added in API
    #: microversion 1.74.
    upper_bound = resource.Body('upper_bound', type=int)
    #: The current value of the setting.
    value = resource.Body('value')

    def _translate_response(
        self,
        response: requests.Response,
        has_body: bool | None = None,
        error_message: str | None = None,
        *,
        resource_response_key: str | None = None,
    ) -> None:
        # GET /v1/nodes/{node}/bios/{name} wraps the setting in an object
        # keyed by the setting name rather than by a fixed resource key.
        super()._translate_response(
            response,
            has_body=has_body,
            error_message=error_message,
            resource_response_key=resource_response_key or self.id,
        )
