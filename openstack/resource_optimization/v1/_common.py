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

from collections.abc import Generator
from typing import Any, Self

from keystoneauth1 import adapter

from openstack import resource


class Resource(resource.Resource):
    """A resource whose detailed view is requested through the path.

    Watcher collection endpoints, for example ``GET /v1/goals``, return
    summary representations of resources, while the corresponding
    ``/<collection>/detail`` endpoints, for example
    ``GET /v1/goals/detail``, return the full representations.
    """

    base_path: str

    @classmethod
    def list(
        cls,
        session: adapter.Adapter,
        paginated: bool = True,
        base_path: str | None = None,
        allow_unknown_params: bool = False,
        *,
        microversion: str | None = None,
        details: bool = False,
        **params: Any,
    ) -> Generator[Self, None, None]:
        """This method is a generator which yields resource objects.

        This resource object list generator handles pagination and takes
        query params for response filtering.

        :param session: The session to use for making this request.
        :param paginated: ``True`` if a GET to this resource returns
            a paginated series of responses, or ``False`` if a GET returns
            only one page of data. **When paginated is False only one page
            of data will be returned regardless of the API's support of
            pagination.**
        :param base_path: Base part of the URI for listing resources, if
            different from :data:`~openstack.resource.Resource.base_path`.
        :param allow_unknown_params: ``True`` to accept, but discard,
            unknown query parameters. This allows getting list of 'filters'
            and passing everything known to the server. ``False`` will
            result in validation exception when unknown query parameters
            are passed.
        :param microversion: API version to override the negotiated one.
        :param details: Whether to return detailed resource records,
            which are provided by the ``/<collection>/detail`` endpoints.
        :param params: These keyword arguments are passed through the
            :meth:`~openstack.resource.QueryParamter._transpose` method
            to find if any of them match expected query parameters to be
            sent in the *params* argument to
            :meth:`~keystoneauth1.adapter.Adapter.get`. They are
            additionally checked against the
            :data:`~openstack.resource.Resource.base_path` format string
            to see if any path fragments need to be filled in by the
            contents of this argument.
            Parameters supported as filters by the server side are passed
            in the API call, remaining parameters are applied as filters
            to the retrieved results.

        :return: A generator of :class:`Resource` objects.
        :raises: :exc:`~openstack.exceptions.MethodNotSupported` if
            :data:`Resource.allow_list` is not set to ``True``.
        :raises: :exc:`~openstack.exceptions.InvalidResourceQuery` if
            query contains invalid params.
        """
        if not base_path:
            base_path = cls.base_path
            if details:
                base_path += '/detail'

        return super().list(
            session,
            paginated=paginated,
            base_path=base_path,
            allow_unknown_params=allow_unknown_params,
            microversion=microversion,
            **params,
        )
