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

from __future__ import annotations

from collections.abc import Generator
from typing import Any, ClassVar, Literal

from openstack import proxy
from openstack.resource_optimization.v1 import goal as _goal


class Proxy(proxy.Proxy):
    api_version: ClassVar[Literal['1']] = '1'

    # ====== Goals ======

    def goals(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_goal.Goal, None, None]:
        """Retrieve a generator of goals.

        :param details: Whether to return detailed goal records, which are
            provided by the ``/goals/detail`` endpoint. Watcher collection
            endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict the
            goals to be returned. Available parameters include:

            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use the
              ``limit`` parameter to make an initial limited request and
              use the UUID of the last-seen item from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested attribute.

        :returns: A generator of goal instances.
        """
        return self._list(_goal.Goal, details=details, **query)

    def get_goal(
        self,
        goal: str | _goal.Goal,
    ) -> _goal.Goal:
        """Get a single goal.

        :param goal: The value can be the UUID or name of a goal, or a
            :class:`~openstack.resource_optimization.v1.goal.Goal`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.goal.Goal`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            goal matching the criteria could be found.
        """
        return self._get(_goal.Goal, goal)
