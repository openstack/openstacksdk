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
from openstack.resource_optimization.v1 import (
    scoring_engine as _scoring_engine,
)
from openstack.resource_optimization.v1 import service as _service
from openstack.resource_optimization.v1 import strategy as _strategy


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

    # ====== Strategies ======

    def strategies(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_strategy.Strategy, None, None]:
        """Retrieve a generator of strategies.

        :param details: Whether to return detailed strategy records,
            which are provided by the ``/strategies/detail`` endpoint.
            Watcher collection endpoints return summary records by
            default.
        :param query: Optional query parameters to be sent to restrict
            the strategies to be returned. Available parameters include:

            * ``goal``: The UUID or name of a goal to filter strategies
              by.
            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of strategy instances.
        """
        return self._list(_strategy.Strategy, details=details, **query)

    def get_strategy(
        self,
        strategy: str | _strategy.Strategy,
    ) -> _strategy.Strategy:
        """Get a single strategy.

        :param strategy: The value can be the UUID or name of a
            strategy, or a
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            strategy matching the criteria could be found.
        """
        return self._get(_strategy.Strategy, strategy)

    def strategy_states(
        self,
        strategy: str | _strategy.Strategy,
    ) -> Generator[_strategy.StrategyState, None, None]:
        """List the live state entries for a strategy.

        :param strategy: The value can be the UUID or name of a
            strategy, or a
            :class:`~openstack.resource_optimization.v1.strategy.Strategy`
            instance.
        :returns: A generator of
            :class:`~openstack.resource_optimization.v1.strategy.StrategyState`
            entries.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            strategy matching the criteria could be found.
        """
        res = self._get_resource(_strategy.Strategy, strategy)
        return self._list(
            _strategy.StrategyState, strategy_id=res.id, paginated=False
        )

    # ====== Scoring engines ======

    def scoring_engines(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_scoring_engine.ScoringEngine, None, None]:
        """Retrieve a generator of scoring engines.

        :param details: Whether to return detailed scoring engine
            records, which are provided by the
            ``/scoring_engines/detail`` endpoint. Watcher collection
            endpoints return summary records by default.
        :param query: Optional query parameters to be sent to restrict
            the scoring engines to be returned. Available parameters
            include:

            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the UUID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the UUID of the last-seen item from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of scoring engine instances.
        """
        return self._list(
            _scoring_engine.ScoringEngine, details=details, **query
        )

    def get_scoring_engine(
        self,
        scoring_engine: str | _scoring_engine.ScoringEngine,
    ) -> _scoring_engine.ScoringEngine:
        """Get a single scoring engine.

        :param scoring_engine: The value can be the UUID or name of a
            scoring engine, or a
            :class:`~openstack.resource_optimization.v1.scoring_engine.ScoringEngine`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.scoring_engine.ScoringEngine`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            scoring engine matching the criteria could be found.
        """
        return self._get(_scoring_engine.ScoringEngine, scoring_engine)

    # ====== Services ======

    def services(
        self,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_service.Service, None, None]:
        """Retrieve a generator of services.

        :param details: Whether to return detailed service records,
            which are provided by the ``/services/detail`` endpoint.
            Watcher collection endpoints return summary records by
            default.
        :param query: Optional query parameters to be sent to restrict
            the services to be returned. Available parameters include:

            * ``limit``: Requests at most the specified number of items
              be returned from the query.
            * ``marker``: Specifies the ID of the last-seen item. Use
              the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen item from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response by the requested sort
              direction, either ``asc`` (the default) or ``desc``.
            * ``sort_key``: Sorts the response by the requested
              attribute.

        :returns: A generator of service instances.
        """
        return self._list(_service.Service, details=details, **query)

    def get_service(
        self,
        service: str | _service.Service,
    ) -> _service.Service:
        """Get a single service.

        :param service: The value can be the ID or name of a service, or
            a :class:`~openstack.resource_optimization.v1.service.Service`
            instance.
        :returns: One
            :class:`~openstack.resource_optimization.v1.service.Service`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            service matching the criteria could be found.
        """
        return self._get(_service.Service, service)
