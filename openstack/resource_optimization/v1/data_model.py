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

from typing import Any, Self

from keystoneauth1 import adapter

from openstack import resource


class DataModel(resource.Resource):
    """A Watcher cluster data model.

    The data model is not a standard collection or an individually
    addressable resource. Retrieve it with
    :meth:`~openstack.resource_optimization.v1._proxy.Proxy.get_data_model`.
    """

    resource_key = None
    resources_key = None
    base_path = '/data_model'

    # The data model API was added in version 1.3. Version 1.6 added the
    # optional ``server_pinned_az`` and ``server_flavor_extra_specs``
    # attributes to compute context entries.
    _min_microversion = '1.3'
    _max_microversion = '1.6'

    # capabilities
    allow_create = False
    allow_fetch = True
    allow_commit = False
    allow_delete = False
    allow_list = False
    allow_patch = False

    # Data model reads do not address a resource by ID.
    requires_id = False

    #: The type of data model to request. This is only used when fetching
    #: the data model and is not part of the response.
    data_model_type = resource.Body('data_model_type')
    #: The UUID of an audit used to scope the data model request. This is
    #: only used when fetching the data model and is not part of the
    #: response.
    audit_uuid = resource.Body('audit_uuid')
    #: The cluster data model entries.
    context = resource.Body('context', type=list)

    def fetch(
        self,
        session: adapter.Adapter,
        requires_id: bool = False,
        base_path: str | None = None,
        error_message: str | None = None,
        skip_cache: bool = False,
        *,
        resource_response_key: str | None = None,
        microversion: str | None = None,
        **params: Any,
    ) -> Self:
        if self.data_model_type is not None:
            params.setdefault('data_model_type', self.data_model_type)
        if self.audit_uuid is not None:
            params.setdefault('audit_uuid', self.audit_uuid)

        return super().fetch(
            session,
            requires_id=requires_id,
            base_path=base_path,
            error_message=error_message,
            skip_cache=skip_cache,
            resource_response_key=resource_response_key,
            microversion=microversion,
            **params,
        )
