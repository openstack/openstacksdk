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

from collections.abc import Callable, Generator, Iterable, Mapping
from typing import Any, ClassVar, Literal, overload
import warnings

import requests

from openstack._utils import renamed_param
from openstack.baremetal.v1 import _common
from openstack.baremetal.v1 import allocation as _allocation
from openstack.baremetal.v1 import bios as _bios
from openstack.baremetal.v1 import chassis as _chassis
from openstack.baremetal.v1 import conductor as _conductor
from openstack.baremetal.v1 import deploy_templates as _deploytemplates
from openstack.baremetal.v1 import driver as _driver
from openstack.baremetal.v1 import history as _history
from openstack.baremetal.v1 import inspection_rules as _inspectionrules
from openstack.baremetal.v1 import node as _node
from openstack.baremetal.v1 import port as _port
from openstack.baremetal.v1 import port_group as _portgroup
from openstack.baremetal.v1 import runbooks as _runbooks
from openstack.baremetal.v1 import shard as _shard
from openstack.baremetal.v1 import volume_connector as _volumeconnector
from openstack.baremetal.v1 import volume_target as _volumetarget
from openstack import exceptions
from openstack import fields as _fields
from openstack import proxy
from openstack import resource
from openstack import utils
from openstack import warnings as os_warnings


class Proxy(proxy.Proxy):
    api_version: ClassVar[Literal['1']] = '1'

    retriable_status_codes = _common.RETRIABLE_STATUS_CODES

    _resource_registry = {
        "allocation": _allocation.Allocation,
        "bios_setting": _bios.BiosSetting,
        "chassis": _chassis.Chassis,
        "conductor": _conductor.Conductor,
        "deploy_template": _deploytemplates.DeployTemplate,
        "driver": _driver.Driver,
        "node": _node.Node,
        "port": _port.Port,
        "port_group": _portgroup.PortGroup,
        "runbook": _runbooks.Runbook,
        "shard": _shard.Shard,
        "volume_connector": _volumeconnector.VolumeConnector,
        "volume_target": _volumetarget.VolumeTarget,
        "inspection_rules": _inspectionrules.InspectionRule,
        "history": _history.History,
    }

    def _get_with_fields(
        self,
        resource_type: type[resource.ResourceT],
        value: resource.ResourceT | str,
        fields: list[str] | None = None,
    ) -> resource.ResourceT:
        """Fetch a bare metal resource.

        :param resource_type: The type of resource to get.
        :param value: The value to get. Can be either the ID of a
            resource or a :class:`~openstack.resource.Resource`
            subclass.
        :param fields: Limit the resource fields to fetch.

        :returns: The result of the ``fetch``
        """
        res = self._get_resource(resource_type, value)
        err_msg = f"No {resource_type.__name__} found for {value}"
        if fields:
            field_mapping = {
                key: val.name
                for key, val in resource_type.__dict__.items()
                if isinstance(val, _fields.Body)
            }
            return res.fetch(
                self,
                error_message=err_msg,
                fields=','.join(field_mapping.get(x, x) for x in fields),
            )
        return res.fetch(self, error_message=err_msg)

    # ====== Chassis ======

    def chassis(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_chassis.Chassis, None, None]:
        """Retrieve a generator of chassis.

        :param details: A boolean indicating whether the detailed information
            for every chassis should be returned.
        :param query: Optional query parameters to be sent to
            restrict the chassis to be returned. Available parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen chassis. Use the
              ``limit`` parameter to make an initial limited request and
              use the ID of the last-seen chassis from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of chassis instances.
        """
        return self._list(_chassis.Chassis, details=details, **query)

    def create_chassis(self, **attrs: Any) -> _chassis.Chassis:
        """Create a new chassis from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.chassis.Chassis`.

        :returns: The results of chassis creation.
        """
        return self._create(_chassis.Chassis, **attrs)

    # TODO(stephenfin): Delete this. You can't lookup a chassis by name so this
    # is identical to get_chassis
    @overload
    def find_chassis(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _chassis.Chassis: ...

    @overload
    def find_chassis(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _chassis.Chassis | None: ...

    def find_chassis(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _chassis.Chassis | None:
        """Find a single chassis.

        :param name_or_id: The ID of a chassis.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the chassis does not exist.  When set to `True``, None will
            be returned when attempting to find a nonexistent chassis.
        :param details: A boolean indicating whether the detailed information
            for the chassis should be returned.

        :returns: One :class:`~openstack.baremetal.v1.chassis.Chassis` object
            or None.
        """
        warnings.warn(
            "The 'find_chassis' method is deprecated; use 'get_chassis' "
            "instead.",
            os_warnings.RemovedInSDK50Warning,
        )

        return self._find(
            _chassis.Chassis,
            name_or_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_chassis(
        self,
        chassis: str | _chassis.Chassis,
        fields: list[str] | None = None,
    ) -> _chassis.Chassis:
        """Get a specific chassis.

        :param chassis: The value can be the ID of a chassis or a
            :class:`~openstack.baremetal.v1.chassis.Chassis` instance.
        :param fields: Limit the resource fields to fetch.

        :returns: One :class:`~openstack.baremetal.v1.chassis.Chassis`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            chassis matching the name or ID could be found.
        """
        return self._get_with_fields(_chassis.Chassis, chassis, fields=fields)

    def update_chassis(
        self, chassis: str | _chassis.Chassis, **attrs: Any
    ) -> _chassis.Chassis:
        """Update a chassis.

        :param chassis: Either the ID of a chassis, or an instance
            of :class:`~openstack.baremetal.v1.chassis.Chassis`.
        :param attrs: The attributes to update on the chassis represented
            by the ``chassis`` parameter.

        :returns: The updated chassis.
        """
        return self._update(_chassis.Chassis, chassis, **attrs)

    def patch_chassis(
        self, chassis: _chassis.Chassis, patch: list[dict[str, Any]]
    ) -> _chassis.Chassis:
        """Apply a JSON patch to the chassis.

        :param chassis: The value can be the ID of a chassis or a
            :class:`~openstack.baremetal.v1.chassis.Chassis` instance.
        :param patch: JSON patch to apply.

        :returns: The updated chassis.
        """
        return self._patch(_chassis.Chassis, chassis, patch)

    # TODO(stephenfin): This method should return None
    def delete_chassis(
        self, chassis: str | _chassis.Chassis, ignore_missing: bool = True
    ) -> _chassis.Chassis | None:
        """Delete a chassis.

        :param chassis: The value can be either the ID of a chassis or
            a :class:`~openstack.baremetal.v1.chassis.Chassis` instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the chassis could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            chassis.

        :returns: The instance of the chassis which was deleted.
        """
        return self._delete(
            _chassis.Chassis, chassis, ignore_missing=ignore_missing
        )

    # ====== Drivers ======

    def drivers(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_driver.Driver, None, None]:
        """Retrieve a generator of drivers.

        :param details: A boolean indicating whether the detailed
            information for every driver should be returned.
        :param query: Optional query parameters to be sent to limit
            the resources being returned. Available parameters include:

            * ``type``: Only return drivers of the specified type, either
              ``classic`` or ``dynamic``.

        :returns: A generator of driver instances.
        """
        # NOTE(dtantsur): details are available starting with API microversion
        # 1.30. Thus we do not send any value if not needed.
        if details:
            query['details'] = True
        return self._list(_driver.Driver, **query)

    def get_driver(self, driver: str | _driver.Driver) -> _driver.Driver:
        """Get a specific driver.

        :param driver: The value can be the name of a driver or a
            :class:`~openstack.baremetal.v1.driver.Driver` instance.

        :returns: One :class:`~openstack.baremetal.v1.driver.Driver`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            driver matching the name could be found.
        """
        return self._get(_driver.Driver, driver)

    def get_driver_properties(
        self, driver: str | _driver.Driver
    ) -> dict[str, str]:
        """Get the properties a driver accepts in a node's driver_info.

        :param driver: The value can be the name of a driver or a
            :class:`~openstack.baremetal.v1.driver.Driver` instance.
        :returns: A dict mapping each property name to its description.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            driver matching the name could be found.
        """
        res = self._get_resource(_driver.Driver, driver)
        return res.get_properties(self)

    def get_driver_raid_logical_disk_properties(
        self, driver: str | _driver.Driver
    ) -> dict[str, object]:
        """Get the RAID logical disk properties supported by a driver.

        These are the properties that can be used in a node's
        ``target_raid_config``.

        :param driver: The value can be the name of a driver or a
            :class:`~openstack.baremetal.v1.driver.Driver` instance.
        :returns: A dict mapping each logical disk property name to its
            description.
        :raises: :class:`~openstack.exceptions.NotSupported` if the server
            does not support API microversion 1.12.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            driver matching the name could be found, or the driver does not
            support RAID configuration.
        """
        res = self._get_resource(_driver.Driver, driver)
        return res.get_raid_logical_disk_properties(self)

    def list_driver_vendor_passthru(
        self, driver: str | _driver.Driver
    ) -> dict[str, object]:
        """Get driver's vendor_passthru methods.

        :param driver: The value can be the name of a driver or a
            :class:`~openstack.baremetal.v1.driver.Driver` instance.

        :returns: One :dict: of vendor methods with corresponding usages
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            driver matching the name could be found.
        """
        driver = self.get_driver(driver)
        return driver.list_vendor_passthru(self)

    def call_driver_vendor_passthru(
        self,
        driver: str | _driver.Driver,
        verb: str,
        method: str,
        body: dict[str, object] | None = None,
    ) -> requests.Response:
        """Call driver's vendor_passthru method.

        :param driver: The value can be the name of a driver or a
            :class:`~openstack.baremetal.v1.driver.Driver` instance.
        :param verb: One of GET, POST, PUT, DELETE,
            depending on the driver and method.
        :param method: Name of vendor method.
        :param body: passed to the vendor function as json body.

        :returns: Server response
        """
        return self.get_driver(driver).call_vendor_passthru(
            self, verb, method, body
        )

    # ====== Nodes ======

    def nodes(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_node.Node, None, None]:
        """Retrieve a generator of nodes.

        :param details: A boolean indicating whether the detailed information
            for every node should be returned.
        :param query: Optional query parameters to be sent to restrict
            the nodes returned. Available parameters include:

            * ``associated``: Only return those which are, or are not,
              associated with an ``instance_id``.
            * ``chassis_id``: Only return those in the chassis with the
              specified UUID.
            * ``conductor``: Only return those managed by the specified
              conductor host.
            * ``conductor_group``: Only return those in the specified
              ``conductor_group``.
            * ``description_contains``: Only return those whose
              ``description`` contains the specified string.
            * ``driver``: Only return those with the specified ``driver``.
            * ``fault``: Only return those with the specified fault type.
            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``instance_id``: Only return the node with this specific instance
              UUID or an empty set if not found.
            * ``is_maintenance``: Only return those with ``maintenance`` set to
              ``True`` or ``False``.
            * ``is_retired``: Only return those with ``retired`` set to
              ``True`` or ``False``.
            * ``lessee``: Only return those leased to the specified project.
            * ``limit``: Requests at most the specified number of nodes be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen node. Use the
              ``limit`` parameter to make an initial limited request and
              use the ID of the last-seen node from the response as
              the ``marker`` value in a subsequent limited request.
            * ``owner``: Only return those owned by the specified project.
            * ``project``: Only return those owned by, or leased to, the
              specified project.
            * ``provision_state``: Only return those nodes with the specified
              ``provision_state``.
            * ``resource_class``: Only return those with the specified
              ``resource_class``.
            * ``shard``: Only return nodes matching the supplied shard key.
            * ``sharded``: Only return those which do, or do not, have a
              ``shard`` set.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of :class:`~openstack.baremetal.v1.node.Node`
        """
        return self._list(_node.Node, details=details, **query)

    def create_node(self, **attrs: Any) -> _node.Node:
        """Create a new node from attributes.

        See :meth:`~openstack.baremetal.v1.node.Node.create` for an explanation
        of the initial provision state.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.node.Node`.

        :returns: The results of node creation.
        """
        return self._create(_node.Node, **attrs)

    @overload
    def find_node(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _node.Node: ...

    @overload
    def find_node(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _node.Node | None: ...

    def find_node(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _node.Node | None:
        """Find a single node.

        :param name_or_id: The name or ID of a node.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the node does not exist.  When set to `True``, None will
            be returned when attempting to find a nonexistent node.
        :param details: A boolean indicating whether the detailed information
            for the node should be returned.
        :returns: One :class:`~openstack.baremetal.v1.node.Node` object
            or None.
        """
        return self._find(
            _node.Node,
            name_or_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_node(
        self,
        node: str | _node.Node,
        fields: list[str] | None = None,
    ) -> _node.Node:
        """Get a specific node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param fields: Limit the resource fields to fetch.

        :returns: One :class:`~openstack.baremetal.v1.node.Node`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            node matching the name or ID could be found.
        """
        return self._get_with_fields(_node.Node, node, fields=fields)

    def get_node_inventory(self, node: str | _node.Node) -> dict[str, object]:
        """Get a specific node's hardware inventory.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.

        :returns: The node inventory
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            inventory could be found.
        """
        res = self._get_resource(_node.Node, node)
        return res.get_node_inventory(self)

    def update_node(
        self,
        node: str | _node.Node,
        retry_on_conflict: bool = True,
        **attrs: Any,
    ) -> _node.Node:
        """Update a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param retry_on_conflict: Whether to retry HTTP CONFLICT error.
            Most of the time it can be retried, since it is caused by the node
            being locked. However, when setting ``instance_id``, this is
            a normal code and should not be retried.
        :param attrs: The attributes to update on the node represented
            by the ``node`` parameter.

        :returns: The updated node.
        """
        res = self._get_resource(_node.Node, node, **attrs)
        return res.commit(self, retry_on_conflict=retry_on_conflict)

    def patch_node(
        self,
        node: str | _node.Node,
        patch: list[dict[str, Any]],
        reset_interfaces: bool | None = None,
        retry_on_conflict: bool = True,
    ) -> _node.Node:
        """Apply a JSON patch to the node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param patch: JSON patch to apply.
        :param reset_interfaces: whether to reset the node hardware
            interfaces to their defaults. This works only when changing
            drivers. Added in API microversion 1.45.
        :param retry_on_conflict: Whether to retry HTTP CONFLICT error.
            Most of the time it can be retried, since it is caused by the node
            being locked. However, when setting ``instance_id``, this is
            a normal code and should not be retried.

            See `Update Node
            <https://docs.openstack.org/api-ref/baremetal/?expanded=update-node-detail#update-node>`_
            for details.

        :returns: The updated node.
        """
        # this can't use the _patch helper since it passes custom attributes
        return self._get_resource(_node.Node, node).patch(
            self,
            patch,
            retry_on_conflict=retry_on_conflict,
            reset_interfaces=reset_interfaces,
        )

    def set_node_provision_state(
        self,
        node: str | _node.Node,
        target: str,
        config_drive: str | bytes | dict[str, object] | None = None,
        clean_steps: list[dict[str, object]] | None = None,
        rescue_password: str | None = None,
        wait: bool = False,
        timeout: float | None = None,
        deploy_steps: list[dict[str, object]] | None = None,
    ) -> _node.Node:
        """Run an action modifying node's provision state.

        This call is asynchronous, it will return success as soon as the Bare
        Metal service acknowledges the request.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param target: Provisioning action, e.g. ``active``, ``provide``.
            See the Bare Metal service documentation for available actions.
        :param config_drive: Config drive to pass to the node, only valid
            for ``active` and ``rebuild`` targets. You can use functions from
            :mod:`openstack.baremetal.configdrive` to build it.
        :param clean_steps: Clean steps to execute, only valid for ``clean``
            target.
        :param rescue_password: Password for the rescue operation, only valid
            for ``rescue`` target.
        :param wait: Whether to wait for the node to get into the expected
            state. The expected state is determined from a combination of
            the current provision state and ``target``.
        :param timeout: If ``wait`` is set to ``True``, specifies how much (in
            seconds) to wait for the expected state to be reached. The value of
            ``None`` (the default) means no client-side timeout.
        :param deploy_steps: Deploy steps to execute, only valid for ``active``
            and ``rebuild`` target.

        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        :raises: ValueError if ``config_drive``, ``clean_steps``,
            ``deploy_steps`` or ``rescue_password`` are provided with an
            invalid ``target``.
        """
        res = self._get_resource(_node.Node, node)
        return res.set_provision_state(
            self,
            target,
            config_drive=config_drive,
            clean_steps=clean_steps,
            rescue_password=rescue_password,
            wait=wait,
            timeout=timeout,
            deploy_steps=deploy_steps,
        )

    def get_node_boot_device(
        self, node: str | _node.Node
    ) -> dict[str, object]:
        """Get node boot device

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: The node boot device
        """
        res = self._get_resource(_node.Node, node)
        return res.get_boot_device(self)

    def set_node_boot_device(
        self,
        node: str | _node.Node,
        boot_device: str,
        persistent: bool = False,
    ) -> None:
        """Set node boot device

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param boot_device: Boot device to assign to the node.
        :param persistent: If the boot device change is maintained after node
            reboot
        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        """
        res = self._get_resource(_node.Node, node)
        return res.set_boot_device(self, boot_device, persistent=persistent)

    def get_node_supported_boot_devices(
        self, node: str | _node.Node
    ) -> dict[str, object]:
        """Get supported boot devices for node

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: The node boot device
        """
        res = self._get_resource(_node.Node, node)
        return res.get_supported_boot_devices(self)

    def set_node_boot_mode(self, node: str | _node.Node, target: str) -> None:
        """Make a request to change node's boot mode

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param target: Boot mode to set for node, one of either 'uefi'/'bios'.
        """
        res = self._get_resource(_node.Node, node)
        return res.set_boot_mode(self, target)

    def set_node_secure_boot(
        self, node: str | _node.Node, target: bool
    ) -> None:
        """Make a request to change node's secure boot state

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param target: Boolean indicating secure boot state to set.
            True/False corresponding to 'on'/'off' respectively.
        """
        res = self._get_resource(_node.Node, node)
        return res.set_secure_boot(self, target)

    def inject_nmi_to_node(self, node: str | _node.Node) -> None:
        """Inject NMI to node.

        Injects a non-maskable interrupt (NMI) message to the node. This is
        used when response time is critical, such as during non-recoverable
        hardware errors. In addition, virsh inject-nmi is useful for triggering
        a crashdump in Windows guests.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: None
        """
        res = self._get_resource(_node.Node, node)
        res.inject_nmi(self)

    @overload
    def wait_for_nodes_provision_state(
        self,
        nodes: list[str | _node.Node],
        expected_state: str,
        timeout: float | None = None,
        abort_on_failed_state: bool = True,
        fail: Literal[False] = False,
    ) -> _node.WaitResult: ...

    @overload
    def wait_for_nodes_provision_state(
        self,
        nodes: list[str | _node.Node],
        expected_state: str,
        timeout: float | None = None,
        abort_on_failed_state: bool = True,
        fail: bool = True,
    ) -> list[_node.Node]: ...

    def wait_for_nodes_provision_state(
        self,
        nodes: list[str | _node.Node],
        expected_state: str,
        timeout: float | None = None,
        abort_on_failed_state: bool = True,
        fail: bool = True,
    ) -> list[_node.Node] | _node.WaitResult:
        """Wait for the nodes to reach the expected state.

        :param nodes: List of nodes - name, ID or
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param expected_state: The expected provisioning state to reach.
        :param timeout: If ``wait`` is set to ``True``, specifies how much (in
            seconds) to wait for the expected state to be reached. The value of
            ``None`` (the default) means no client-side timeout.
        :param abort_on_failed_state: If ``True`` (the default), abort waiting
            if any node reaches a failure state which does not match the
            expected one. Note that the failure state for ``enroll`` ->
            ``manageable`` transition is ``enroll`` again.
        :param fail: If set to ``False`` this call will not raise on timeouts
            and provisioning failures.

        :returns: If `fail` is ``True`` (the default), the list of
            :class:`~openstack.baremetal.v1.node.Node` instances that reached
            the requested state. If `fail` is ``False``, a
            :class:`~openstack.baremetal.v1.node.WaitResult` named tuple.
        :raises: :class:`~openstack.exceptions.ResourceFailure` if a node
            reaches an error state and ``abort_on_failed_state`` is ``True``.
        :raises: :class:`~openstack.exceptions.ResourceTimeout` on timeout.
        """
        log_nodes = ', '.join(
            n.id if isinstance(n, _node.Node) else n for n in nodes
        )

        finished: list[_node.Node] = []
        failed: list[_node.Node] = []
        remaining: list[_node.Node] = []
        # Use an Iterable so that list[Node] (from subsequent iterations) can
        # be assigned back without a variance error on list[str | Node].
        node_refs: Iterable[str | _node.Node] = nodes
        try:
            for count in utils.iterate_timeout(
                timeout,
                f"Timeout waiting for nodes {log_nodes} to reach "
                f"target state '{expected_state}'",
            ):
                remaining = []
                for n in [self.get_node(n) for n in node_refs]:
                    try:
                        if n._check_state_reached(
                            self, expected_state, abort_on_failed_state
                        ):
                            finished.append(n)
                        else:
                            remaining.append(n)
                    except exceptions.ResourceFailure:
                        if fail:
                            raise
                        else:
                            failed.append(n)

                node_refs = remaining
                if not remaining:
                    if fail:
                        return finished
                    else:
                        return _node.WaitResult(finished, failed, [])

                self.log.debug(
                    'Still waiting for nodes %(nodes)s to reach state '
                    '"%(target)s"',
                    {
                        'nodes': ', '.join(n.id for n in remaining),
                        'target': expected_state,
                    },
                )
        except exceptions.ResourceTimeout:
            if fail:
                raise
            else:
                return _node.WaitResult(finished, failed, remaining)

        assert False, "unreachable"

    def set_node_power_state(
        self,
        node: str | _node.Node,
        target: str | _node.PowerAction,
        wait: bool = False,
        timeout: float | None = None,
    ) -> None:
        """Run an action modifying node's power state.

        This call is asynchronous, it will return success as soon as the Bare
        Metal service acknowledges the request.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param target: Target power state, one of
            :class:`~openstack.baremetal.v1.node.PowerAction` or a string.
        :param wait: Whether to wait for the node to get into the expected
            state.
        :param timeout: If ``wait`` is set to ``True``, specifies how much (in
            seconds) to wait for the expected state to be reached. The value of
            ``None`` (the default) means no client-side timeout.
        """
        self._get_resource(_node.Node, node).set_power_state(
            self, target, wait=wait, timeout=timeout
        )

    def wait_for_node_power_state(
        self,
        node: str | _node.Node,
        expected_state: str,
        timeout: float | None = None,
    ) -> _node.Node:
        """Wait for the node to reach the power state.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param timeout: How much (in seconds) to wait for the target state
            to be reached. The value of ``None`` (the default) means
            no timeout.

        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        """
        res = self._get_resource(_node.Node, node)
        return res.wait_for_power_state(self, expected_state, timeout=timeout)

    def wait_for_node_reservation(
        self,
        node: str | _node.Node,
        timeout: float | None = None,
    ) -> _node.Node:
        """Wait for a lock on the node to be released.

        Bare metal nodes in ironic have a reservation lock that
        is used to represent that a conductor has locked the node
        while performing some sort of action, such as changing
        configuration as a result of a machine state change.

        This lock can occur during power syncronization, and prevents
        updates to objects attached to the node, such as ports.

        Note that nothing prevents a conductor from acquiring the lock again
        after this call returns, so it should be treated as best effort.

        Returns immediately if there is no reservation on the node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param timeout: How much (in seconds) to wait for the lock to be
            released. The value of ``None`` (the default) means no timeout.

        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        """
        res = self._get_resource(_node.Node, node)
        return res.wait_for_reservation(self, timeout=timeout)

    def validate_node(
        self,
        node: str | _node.Node,
        required: tuple[str, ...] | list[str] = ('boot', 'deploy', 'power'),
    ) -> dict[str, _node.ValidationResult]:
        """Validate required information on a node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param required: List of interfaces that are required to pass
            validation. The default value is the list of minimum required
            interfaces for provisioning.

        :returns: dict mapping interface names to
            :class:`~openstack.baremetal.v1.node.ValidationResult` objects.
        :raises: :exc:`~openstack.exceptions.ValidationException` if validation
            fails for a required interface.
        """
        res = self._get_resource(_node.Node, node)
        return res.validate(self, required=required)

    def set_node_maintenance(
        self, node: str | _node.Node, reason: str | None = None
    ) -> _node.Node:
        """Enable maintenance mode on the node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param reason: Optional reason for maintenance.
        :returns: This :class:`Node` instance.
        """
        res = self._get_resource(_node.Node, node)
        return res.set_maintenance(self, reason)

    def unset_node_maintenance(self, node: str | _node.Node) -> _node.Node:
        """Disable maintenance mode on the node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: This :class:`Node` instance.
        """
        res = self._get_resource(_node.Node, node)
        return res.unset_maintenance(self)

    # TODO(stephenfin): This method should return None
    def delete_node(
        self, node: str | _node.Node, ignore_missing: bool = True
    ) -> _node.Node | None:
        """Delete a node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the node could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            node.

        :returns: The instance of the node which was deleted.
        """
        return self._delete(_node.Node, node, ignore_missing=ignore_missing)

    # ====== Node Actions ======

    def add_node_trait(self, node: str | _node.Node, trait: str) -> None:
        """Add a trait to a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param trait: trait to remove from the node.
        :returns: The updated node
        """
        res = self._get_resource(_node.Node, node)
        return res.add_trait(self, trait)

    def remove_node_trait(
        self,
        node: str | _node.Node,
        trait: str,
        ignore_missing: bool = True,
    ) -> bool:
        """Remove a trait from a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param trait: trait to remove from the node.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the trait could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            trait.
        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        """
        res = self._get_resource(_node.Node, node)
        return res.remove_trait(self, trait, ignore_missing=ignore_missing)

    def call_node_vendor_passthru(
        self,
        node: str | _node.Node,
        verb: str,
        method: str,
        body: dict[str, object] | None = None,
    ) -> requests.Response:
        """Calls vendor_passthru for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param verb: The HTTP verb, one of GET, SET, POST, DELETE.
        :param method: The method to call using vendor_passthru.
        :param body: The JSON body in the HTTP call.
        :returns: The raw response from the method.
        """
        res = self._get_resource(_node.Node, node)
        return res.call_vendor_passthru(self, verb, method, body)

    def list_node_vendor_passthru(
        self, node: str | _node.Node
    ) -> dict[str, object]:
        """Lists vendor_passthru for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: A list of vendor_passthru methods for the node.
        """
        res = self._get_resource(_node.Node, node)
        return res.list_vendor_passthru(self)

    def get_node_console(self, node: str | _node.Node) -> dict[str, object]:
        """Get the console for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: Connection information for the console.
        """
        res = self._get_resource(_node.Node, node)
        return res.get_console(self)

    def enable_node_console(self, node: str | _node.Node) -> None:
        """Enable the console for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: None
        """
        res = self._get_resource(_node.Node, node)
        return res.set_console_mode(self, True)

    def disable_node_console(self, node: str | _node.Node) -> None:
        """Disable the console for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: None
        """
        res = self._get_resource(_node.Node, node)
        return res.set_console_mode(self, False)

    def set_node_traits(
        self, node: str | _node.Node, traits: list[str]
    ) -> None:
        """Set traits for a node.

        Removes any existing traits and adds the traits passed in to this
        method.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param traits: list of traits to add to the node.
        :returns: The updated :class:`~openstack.baremetal.v1.node.Node`
        """
        res = self._get_resource(_node.Node, node)
        return res.set_traits(self, traits)

    def list_node_firmware(
        self, node: str | _node.Node
    ) -> list[dict[str, object]]:
        """Lists firmware components for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: A list of the node's firmware components.
        """
        res = self._get_resource(_node.Node, node)
        return res.list_firmware(self)

    def set_node_target_raid_config(
        self,
        node: str | _node.Node,
        target_raid_config: Mapping[str, Any],
    ) -> None:
        """Set the target RAID configuration of a node.

        The configuration is applied the next time the node goes through
        cleaning with the ``create_configuration`` RAID clean step. Use
        :meth:`get_driver_raid_logical_disk_properties` to find the logical
        disk properties the node's driver supports.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param target_raid_config: The desired RAID configuration, normally
            a dict with a ``logical_disks`` list. Pass an empty dict to
            clear the target RAID configuration.
        :returns: ``None``
        :raises: :class:`~openstack.exceptions.NotSupported` if the server
            does not support API microversion 1.12.
        """
        res = self._get_resource(_node.Node, node)
        res.set_target_raid_config(self, target_raid_config)

    def fetch_node_states(self, node: str | _node.Node) -> _node.Node:
        """Fetch a node's current and target states.

        This is a lighter-weight alternative to :meth:`get_node` when only
        the node's states are needed. See
        :meth:`~openstack.baremetal.v1.node.Node.fetch_states` for the
        fields that are populated.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: The :class:`~openstack.baremetal.v1.node.Node` with its
            state fields updated.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            node matching the name or ID could be found.
        """
        res = self._get_resource(_node.Node, node)
        return res.fetch_states(self)

    def node_children(self, node: str | _node.Node) -> list[str]:
        """List the IDs of a node's child nodes.

        To get the child nodes themselves, use :meth:`nodes` with the
        ``parent_node`` query parameter instead.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: A list of the UUIDs of nodes whose ``parent_node`` is the
            given node.
        :raises: :class:`~openstack.exceptions.NotSupported` if the server
            does not support API microversion 1.83.
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            node matching the name or ID could be found.
        """
        res = self._get_resource(_node.Node, node)
        return res.children(self)

    # ====== BIOS Settings ======

    def bios_settings(
        self,
        node: str | _node.Node,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_bios.BiosSetting, None, None]:
        """Retrieve a generator of BIOS settings for a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param details: A boolean indicating whether the BIOS registry
            information for every setting should be returned. Requires API
            microversion 1.74.
        :param query: Optional query parameters to be sent to restrict the
            settings returned. Available parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. Can not be combined with ``details``.
              Requires API microversion 1.74.

        :returns: A generator of
            :class:`~openstack.baremetal.v1.bios.BiosSetting` instances.
        :raises: :class:`~openstack.exceptions.NotSupported` if ``details``
            or ``fields`` is requested and the server does not support API
            microversion 1.74.
        """
        if (details or 'fields' in query) and not utils.supports_microversion(
            self, _common.BIOS_REGISTRY_VERSION
        ):
            raise exceptions.NotSupported(
                'Listing BIOS settings with details or fields requires API '
                f'microversion {_common.BIOS_REGISTRY_VERSION}, which is not '
                'supported by the server'
            )
        if details:
            query['detail'] = True
        node_id = resource.Resource._get_id(node)
        return self._list(_bios.BiosSetting, node_id=node_id, **query)

    def get_bios_setting(
        self,
        node: str | _node.Node,
        setting: str | _bios.BiosSetting,
    ) -> _bios.BiosSetting:
        """Get a specific BIOS setting of a node.

        :param node: The value can be the name or ID of a node or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param setting: The name of the BIOS setting or a
            :class:`~openstack.baremetal.v1.bios.BiosSetting` instance.
        :returns: One :class:`~openstack.baremetal.v1.bios.BiosSetting`
        :raises: :class:`~openstack.exceptions.NotFoundException` when the
            node has no BIOS setting with this name.
        """
        node_id = resource.Resource._get_id(node)
        return self._get(_bios.BiosSetting, setting, node_id=node_id)

    # ====== Ports ======

    def ports(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_port.Port, None, None]:
        """Retrieve a generator of ports.

        :param details: A boolean indicating whether the detailed information
            for every port should be returned.
        :param query: Optional query parameters to be sent to restrict
            the ports returned. Available parameters include:

            * ``address``: Only return ports with the specified physical
              hardware address, typically a MAC address.
            * ``conductor_groups``: Only return ports associated with nodes
              in the specified conductor group(s).
            * ``driver``: Only return those with the specified ``driver``.
            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of ports be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen port. Use the
              ``limit`` parameter to make an initial limited request and
              use the ID of the last-seen port from the response as
              the ``marker`` value in a subsequent limited request.
            * ``node``:only return the ones associated with this specific node
              (name or UUID), or an empty set if not found.
            * ``node_id``:only return the ones associated with this specific
              node UUID, or an empty set if not found.
            * ``portgroup``: only return the ports associated with this
              specific Portgroup (name or UUID), or an empty set if not
              found.  Added in API microversion 1.24.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of port instances.
        """
        return self._list(_port.Port, details=details, **query)

    def create_port(self, **attrs: Any) -> _port.Port:
        """Create a new port from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.port.Port`.

        :returns: The results of port creation.
        """
        return self._create(_port.Port, **attrs)

    # TODO(stephenfin): Delete this. You can't lookup a port by name so this is
    # identical to get_port
    @overload
    def find_port(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _port.Port: ...

    @overload
    def find_port(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _port.Port | None: ...

    def find_port(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _port.Port | None:
        """Find a single port.

        :param name_or_id: The ID of a port.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the port does not exist.  When set to `True``, None will
            be returned when attempting to find a nonexistent port.
        :param details: A boolean indicating whether the detailed information
            for every port should be returned.
        :returns: One :class:`~openstack.baremetal.v1.port.Port` object
            or None.
        """
        warnings.warn(
            "The 'find_port' method is deprecated; use 'get_port' instead.",
            os_warnings.RemovedInSDK50Warning,
        )

        return self._find(
            _port.Port,
            name_or_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_port(
        self,
        port: str | _port.Port,
        fields: list[str] | None = None,
    ) -> _port.Port:
        """Get a specific port.

        :param port: The value can be the ID of a port or a
            :class:`~openstack.baremetal.v1.port.Port` instance.
        :param fields: Limit the resource fields to fetch.

        :returns: One :class:`~openstack.baremetal.v1.port.Port`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            port matching the name or ID could be found.
        """
        return self._get_with_fields(_port.Port, port, fields=fields)

    def update_port(self, port: str | _port.Port, **attrs: Any) -> _port.Port:
        """Update a port.

        :param port: Either the ID of a port or an instance
            of :class:`~openstack.baremetal.v1.port.Port`.
        :param attrs: The attributes to update on the port represented
            by the ``port`` parameter.

        :returns: The updated port.
        """
        return self._update(_port.Port, port, **attrs)

    def patch_port(
        self, port: _port.Port, patch: list[dict[str, Any]]
    ) -> _port.Port:
        """Apply a JSON patch to the port.

        :param port: The value can be the ID of a port or a
            :class:`~openstack.baremetal.v1.port.Port` instance.
        :param patch: JSON patch to apply.

        :returns: The updated port.
        """
        return self._patch(_port.Port, port, patch)

    # TODO(stephenfin): This method should return None
    def delete_port(
        self, port: str | _port.Port, ignore_missing: bool = True
    ) -> _port.Port | None:
        """Delete a port.

        :param port: The value can be either the ID of a port or
            a :class:`~openstack.baremetal.v1.port.Port` instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the port could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            port.

        :returns: The instance of the port which was deleted.
        """
        return self._delete(_port.Port, port, ignore_missing=ignore_missing)

    # ====== Port Groups ======

    def port_groups(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_portgroup.PortGroup, None, None]:
        """Retrieve a generator of port groups.

        :param details: A boolean indicating whether the detailed information
            for every port group should be returned.
        :param query: Optional query parameters to be sent to restrict
            the port groups returned. Available parameters include:

            * ``address``: Only return portgroups with the specified physical
              hardware address, typically a MAC address.
            * ``conductor_groups``: Only return portgroups associated with
              nodes in the specified conductor group(s).
            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of portgroups
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen portgroup. Use the
              ``limit`` parameter to make an initial limited request and
              use the ID of the last-seen portgroup from the response as
              the ``marker`` value in a subsequent limited request.
            * ``node``:only return the ones associated with this specific node
              (name or UUID), or an empty set if not found.
            * ``shard``: Only return portgroups associated with nodes in the
              specified shard(s).
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of port group instances.
        """
        return self._list(_portgroup.PortGroup, details=details, **query)

    def create_port_group(self, **attrs: Any) -> _portgroup.PortGroup:
        """Create a new portgroup from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.port_group.PortGroup`.

        :returns: The results of portgroup creation.
        """
        return self._create(_portgroup.PortGroup, **attrs)

    @overload
    def find_port_group(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _portgroup.PortGroup: ...

    @overload
    def find_port_group(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _portgroup.PortGroup | None: ...

    def find_port_group(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _portgroup.PortGroup | None:
        """Find a single port group.

        :param name_or_id: The name or ID of a portgroup.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the port group does not exist.  When set to `True``, None will
            be returned when attempting to find a nonexistent port group.
        :param details: A boolean indicating whether the detailed information
            for the port group should be returned.
        :returns: One :class:`~openstack.baremetal.v1.port_group.PortGroup`
            object or None.
        """
        return self._find(
            _portgroup.PortGroup,
            name_or_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_port_group(
        self,
        port_group: str | _portgroup.PortGroup,
        fields: list[str] | None = None,
    ) -> _portgroup.PortGroup:
        """Get a specific port group.

        :param port_group: The value can be the name or ID of a chassis or a
            :class:`~openstack.baremetal.v1.port_group.PortGroup` instance.
        :param fields: Limit the resource fields to fetch.

        :returns: One :class:`~openstack.baremetal.v1.port_group.PortGroup`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            port group matching the name or ID could be found.
        """
        return self._get_with_fields(
            _portgroup.PortGroup, port_group, fields=fields
        )

    def update_port_group(
        self, port_group: str | _portgroup.PortGroup, **attrs: Any
    ) -> _portgroup.PortGroup:
        """Update a port group.

        :param port_group: Either the name or the ID of a port group or
            an instance of
            :class:`~openstack.baremetal.v1.port_group.PortGroup`.
        :param attrs: The attributes to update on the port group
            represented by the ``port_group`` parameter.

        :returns: The updated port group.
        """
        return self._update(_portgroup.PortGroup, port_group, **attrs)

    def patch_port_group(
        self, port_group: _portgroup.PortGroup, patch: list[dict[str, Any]]
    ) -> _portgroup.PortGroup:
        """Apply a JSON patch to the port_group.

        :param port_group: The value can be the ID of a port group or a
            :class:`~openstack.baremetal.v1.port_group.PortGroup` instance.
        :param patch: JSON patch to apply.

        :returns: The updated port group.
        """
        return self._patch(_portgroup.PortGroup, port_group, patch)

    # TODO(stephenfin): This method should return None
    def delete_port_group(
        self,
        port_group: str | _portgroup.PortGroup,
        ignore_missing: bool = True,
    ) -> _portgroup.PortGroup | None:
        """Delete a port group.

        :param port_group: The value can be either the name or ID of a port
            group or a :class:`~openstack.baremetal.v1.port_group.PortGroup`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the port group could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            port group.

        :returns: The instance of the port group which was deleted.
        """
        return self._delete(
            _portgroup.PortGroup, port_group, ignore_missing=ignore_missing
        )

    # ====== Virtual Media ======

    def attach_vmedia_to_node(
        self,
        node: str | _node.Node,
        device_type: str,
        image_url: str,
        image_download_source: str | None = None,
        retry_on_conflict: bool = True,
    ) -> None:
        """Attach virtual media device to a node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param device_type: The type of virtual media device.
        :param image_url: The URL of the image to attach.
        :param image_download_source: The source of the image download.
        :param retry_on_conflict: Whether to retry HTTP CONFLICT errors.
            This can happen when either the virtual media is already used on
            a node or the node is locked. Since the latter happens more often,
            the default value is True.
        :returns: ``None``
        :raises: :exc:`~openstack.exceptions.NotSupported` if the server
            does not support the VMEDIA API.
        """
        res = self._get_resource(_node.Node, node)
        res.attach_vmedia(
            self,
            device_type=device_type,
            image_url=image_url,
            image_download_source=image_download_source,
            retry_on_conflict=retry_on_conflict,
        )

    def detach_vmedia_from_node(
        self,
        node: str | _node.Node,
        device_types: list[str] | None = None,
    ) -> None:
        """Detach virtual media from the node.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param device_types: A list with the types of virtual media
            devices to detach.
        :returns: ``True`` if the virtual media was detached,
            otherwise ``False``.
        :raises: :exc:`~openstack.exceptions.NotSupported` if the server
            does not support the VMEDIA API.
        """
        res = self._get_resource(_node.Node, node)
        return res.detach_vmedia(self, device_types=device_types)

    # ====== VIFs ======

    @renamed_param('port_group_id', 'port_group')
    @renamed_param('port_id', 'port')
    def attach_vif_to_node(
        self,
        node: _node.Node | str,
        vif_id: str,
        retry_on_conflict: bool = True,
        *,
        port: str | _port.Port | None = None,
        port_group: str | _portgroup.PortGroup | None = None,
    ) -> None:
        """Attach a VIF to the node.

        The exact form of the VIF ID depends on the network interface used by
        the node. In the most common case it is a Network service port
        (NOT a Bare Metal port) ID. A VIF can only be attached to one node
        at a time.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param vif_id: Backend-specific VIF ID.
        :param retry_on_conflict: Whether to retry HTTP CONFLICT errors.
            This can happen when either the VIF is already used on a node or
            the node is locked. Since the latter happens more often, the
            default value is True.
        :param port: A UUID or :class:`~openstack.baremetal.v1.port.Port`
            instance of the port to attach the VIF to. Only one of port or
            port_group can be provided.
        :param port_group: A UUID or
            :class:`~openstack.baremetal.v1.port_group.PortGroup` instance of
            the portgroup to attach the VIF to. Only one of port_group or port
            can be provided.
        :return: None
        :raises: :exc:`~openstack.exceptions.NotSupported` if the server
            does not support the VIF API.
        :raises: :exc:`~openstack.exceptions.InvalidRequest` if both port_id
            and port_group_id are provided.
        """
        port_id = resource.Resource._get_id(port) if port else None
        port_group_id = (
            resource.Resource._get_id(port_group) if port_group else None
        )
        self._get_resource(_node.Node, node).attach_vif(
            self,
            vif_id=vif_id,
            retry_on_conflict=retry_on_conflict,
            port_id=port_id,
            port_group_id=port_group_id,
        )

    def detach_vif_from_node(
        self,
        node: str | _node.Node,
        vif_id: str,
        ignore_missing: bool = True,
    ) -> bool:
        """Detach a VIF from the node.

        The exact form of the VIF ID depends on the network interface used by
        the node. In the most common case it is a Network service port
        (NOT a Bare Metal port) ID.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :param vif_id: Backend-specific VIF ID.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the VIF does not exist. Otherwise, ``False``
            is returned.
        :returns: ``True`` if the VIF was detached, otherwise ``False``.
        :raises: :exc:`~openstack.exceptions.NotSupported` if the server
            does not support the VIF API.
        """
        res = self._get_resource(_node.Node, node)
        return res.detach_vif(self, vif_id, ignore_missing=ignore_missing)

    def list_node_vifs(self, node: str | _node.Node) -> list[str]:
        """List IDs of VIFs attached to the node.

        The exact form of the VIF ID depends on the network interface used by
        the node. In the most common case it is a Network service port
        (NOT a Bare Metal port) ID.

        :param node: The value can be either the name or ID of a node or
            a :class:`~openstack.baremetal.v1.node.Node` instance.
        :returns: List of VIF IDs as strings.
        :raises: :exc:`~openstack.exceptions.NotSupported` if the server
            does not support the VIF API.
        """
        res = self._get_resource(_node.Node, node)
        return res.list_vifs(self)

    # ====== Allocations ======

    def allocations(
        self,
        **query: Any,
    ) -> Generator[_allocation.Allocation, None, None]:
        """Retrieve a generator of allocations.

        :param query: Optional query parameters to be sent to restrict
            the allocation to be returned. Available parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen allocation. Use the
              ``limit`` parameter to make an initial limited request and
              use the ID of the last-seen allocation from the response as
              the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of allocation instances.
        """
        return self._list(_allocation.Allocation, **query)

    def create_allocation(self, **attrs: Any) -> _allocation.Allocation:
        """Create a new allocation from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.allocation.Allocation`.

        :returns: The results of allocation creation.
        """
        return self._create(_allocation.Allocation, **attrs)

    def get_allocation(
        self,
        allocation: str | _allocation.Allocation,
        fields: list[str] | None = None,
    ) -> _allocation.Allocation:
        """Get a specific allocation.

        :param allocation: The value can be the name or ID of an allocation or
            a :class:`~openstack.baremetal.v1.allocation.Allocation` instance.
        :param fields: Limit the resource fields to fetch.

        :returns: One :class:`~openstack.baremetal.v1.allocation.Allocation`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            allocation matching the name or ID could be found.
        """
        return self._get_with_fields(
            _allocation.Allocation, allocation, fields=fields
        )

    def update_allocation(
        self, allocation: str | _allocation.Allocation, **attrs: Any
    ) -> _allocation.Allocation:
        """Update an allocation.

        :param allocation: The value can be the name or ID of an allocation or
            a :class:`~openstack.baremetal.v1.allocation.Allocation` instance.
        :param attrs: The attributes to update on the allocation
            represented by the ``allocation`` parameter.

        :returns: The updated allocation.
        """
        return self._update(_allocation.Allocation, allocation, **attrs)

    def patch_allocation(
        self, allocation: _allocation.Allocation, patch: list[dict[str, Any]]
    ) -> _allocation.Allocation:
        """Apply a JSON patch to the allocation.

        :param allocation: The value can be the name or ID of an allocation or
            a :class:`~openstack.baremetal.v1.allocation.Allocation` instance.
        :param patch: JSON patch to apply.

        :returns: The updated allocation.
        """
        return self._patch(_allocation.Allocation, allocation, patch)

    # TODO(stephenfin): This method should return None
    def delete_allocation(
        self,
        allocation: str | _allocation.Allocation,
        ignore_missing: bool = True,
    ) -> _allocation.Allocation | None:
        """Delete an allocation.

        :param allocation: The value can be the name or ID of an allocation or
            a :class:`~openstack.baremetal.v1.allocation.Allocation` instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the allocation could not be found. When set to ``True``, no
            exception will be raised when attempting to delete a non-existent
            allocation.

        :returns: The instance of the allocation which was deleted.
        """
        return self._delete(
            _allocation.Allocation, allocation, ignore_missing=ignore_missing
        )

    def wait_for_allocation(
        self,
        allocation: str | _allocation.Allocation,
        timeout: float | None = None,
        ignore_error: bool = False,
    ) -> _allocation.Allocation:
        """Wait for the allocation to become active.

        :param allocation: The value can be the name or ID of an allocation or
            a :class:`~openstack.baremetal.v1.allocation.Allocation` instance.
        :param timeout: How much (in seconds) to wait for the allocation.
            The value of ``None`` (the default) means no client-side timeout.
        :param ignore_error: If ``True``, this call will raise an exception
            if the allocation reaches the ``error`` state. Otherwise the error
            state is considered successful and the call returns.

        :returns: The instance of the allocation.
        :raises: :class:`~openstack.exceptions.ResourceFailure` if allocation
            fails and ``ignore_error`` is ``False``.
        :raises: :class:`~openstack.exceptions.ResourceTimeout` on timeout.
        """
        res = self._get_resource(_allocation.Allocation, allocation)
        return res.wait(self, timeout=timeout, ignore_error=ignore_error)

    # ====== Volume Connectors ======

    def volume_connectors(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_volumeconnector.VolumeConnector, None, None]:
        """Retrieve a generator of volume_connector.

        :param details: A boolean indicating whether the detailed information
            for every volume_connector should be returned.
        :param query: Optional query parameters to be sent to restrict
            the volume_connectors returned. Available parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of
              volume_connector be returned from the query.
            * ``marker``: Specifies the ID of the last-seen volume_connector.
              Use the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen volume_connector from the
              response as the ``marker`` value in subsequent limited request.
            * ``node``:only return the ones associated with this specific node
              (name or UUID), or an empty set if not found.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of volume_connector instances.
        """
        if details:
            query['detail'] = True
        return self._list(_volumeconnector.VolumeConnector, **query)

    def create_volume_connector(
        self, **attrs: Any
    ) -> _volumeconnector.VolumeConnector:
        """Create a new volume_connector from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.volume_connector.VolumeConnector`.

        :returns: The results of volume_connector creation.
        """
        return self._create(_volumeconnector.VolumeConnector, **attrs)

    # TODO(stephenfin): Delete this. You can't lookup a volume connector by
    # name so this is identical to get_volume_connector
    @overload
    def find_volume_connector(
        self,
        vc_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _volumeconnector.VolumeConnector: ...

    @overload
    def find_volume_connector(
        self,
        vc_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _volumeconnector.VolumeConnector | None: ...

    def find_volume_connector(
        self,
        vc_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _volumeconnector.VolumeConnector | None:
        """Find a single volume connector.

        :param vc_id: The ID of a volume connector.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the volume connector does not exist.  When set to `True``,
            None will be returned when attempting to find a nonexistent
            volume connector.
        :param details: A boolean indicating whether the detailed information
            for the volume connector should be returned.

        :returns: One
            :class:`~openstack.baremetal.v1.volumeconnector.VolumeConnector`
            object or None.
        """
        warnings.warn(
            "The 'find_volume_connector' method is deprecated; use "
            "'get_volume_connector' instead.",
            os_warnings.RemovedInSDK50Warning,
        )

        return self._find(
            _volumeconnector.VolumeConnector,
            vc_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_volume_connector(
        self,
        volume_connector: str | _volumeconnector.VolumeConnector,
        fields: list[str] | None = None,
    ) -> _volumeconnector.VolumeConnector:
        """Get a specific volume_connector.

        :param volume_connector: The value can be the ID of a
            volume_connector or a
            :class:`~openstack.baremetal.v1.volume_connector.VolumeConnector`
            instance.
        :param fields: Limit the resource fields to fetch.`

        :returns: One
            :class: `~openstack.baremetal.v1.volume_connector.VolumeConnector`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            volume_connector matching the name or ID could be found.`
        """
        return self._get_with_fields(
            _volumeconnector.VolumeConnector, volume_connector, fields=fields
        )

    def update_volume_connector(
        self,
        volume_connector: str | _volumeconnector.VolumeConnector,
        **attrs: Any,
    ) -> _volumeconnector.VolumeConnector:
        """Update a volume_connector.

        :param volume_connector: Either the ID of a volume_connector
            or an instance of
            :class:`~openstack.baremetal.v1.volume_connector.VolumeConnector`.
        :param attrs: The attributes to update on the
            volume_connector represented by the ``volume_connector``
            parameter.

        :returns: The updated volume_connector.
        """
        return self._update(
            _volumeconnector.VolumeConnector, volume_connector, **attrs
        )

    def patch_volume_connector(
        self,
        volume_connector: _volumeconnector.VolumeConnector,
        patch: list[dict[str, Any]],
    ) -> _volumeconnector.VolumeConnector:
        """Apply a JSON patch to the volume_connector.

        :param volume_connector: The value can be the ID of a
            volume_connector or a
            :class:`~openstack.baremetal.v1.volume_connector.VolumeConnector`
            instance.
        :param patch: JSON patch to apply.

        :returns: The updated volume_connector.
        """
        return self._patch(
            _volumeconnector.VolumeConnector, volume_connector, patch
        )

    # TODO(stephenfin): This method should return None
    def delete_volume_connector(
        self,
        volume_connector: str | _volumeconnector.VolumeConnector,
        ignore_missing: bool = True,
    ) -> _volumeconnector.VolumeConnector | None:
        """Delete an volume_connector.

        :param volume_connector: The value can be either the ID of a volume
            connector or a
            :class:`~openstack.baremetal.v1.volume_connector.VolumeConnector`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the volume_connector could not be found.
            When set to ``True``, no exception will be raised when
            attempting to delete a non-existent volume_connector.

        :returns: The instance of the volume_connector which was deleted.
        """
        return self._delete(
            _volumeconnector.VolumeConnector,
            volume_connector,
            ignore_missing=ignore_missing,
        )

    # ====== Volume Targets ======

    def volume_targets(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_volumetarget.VolumeTarget, None, None]:
        """Retrieve a generator of volume_target.

        :param details: A boolean indicating whether the detailed information
            for every volume_target should be returned.
        :param query: Optional query parameters to be sent to restrict
            the volume_targets returned. Available parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of
              volume_connector be returned from the query.
            * ``marker``: Specifies the ID of the last-seen volume_target.
              Use the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen volume_target from the
              response as the ``marker`` value in subsequent limited request.
            * ``node``:only return the ones associated with this specific node
              (name or UUID), or an empty set if not found.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of volume_target instances.
        """
        if details:
            query['detail'] = True
        return self._list(_volumetarget.VolumeTarget, **query)

    def create_volume_target(self, **attrs: Any) -> _volumetarget.VolumeTarget:
        """Create a new volume_target from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`.

        :returns: The results of volume_target creation.
        """
        return self._create(_volumetarget.VolumeTarget, **attrs)

    # TODO(stephenfin): Delete this. You can't lookup a volume target by
    # name so this is identical to get_volume_connector
    @overload
    def find_volume_target(
        self,
        vt_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _volumetarget.VolumeTarget: ...

    @overload
    def find_volume_target(
        self,
        vt_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _volumetarget.VolumeTarget | None: ...

    def find_volume_target(
        self,
        vt_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _volumetarget.VolumeTarget | None:
        """Find a single volume target.

        :param vt_id: The ID of a volume target.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the volume connector does not exist.  When set to `True``,
            None will be returned when attempting to find a nonexistent
            volume target.
        :param details: A boolean indicating whether the detailed information
            for the volume target should be returned.

        :returns: One
            :class:`~openstack.baremetal.v1.volumetarget.VolumeTarget`
            object or None.
        """
        warnings.warn(
            "The 'find_volume_target' method is deprecated; use "
            "'get_volume_target' instead.",
            os_warnings.RemovedInSDK50Warning,
        )

        return self._find(
            _volumetarget.VolumeTarget,
            vt_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def get_volume_target(
        self,
        volume_target: str | _volumetarget.VolumeTarget,
        fields: list[str] | None = None,
    ) -> _volumetarget.VolumeTarget:
        """Get a specific volume_target.

        :param volume_target: The value can be the ID of a
            volume_target or a
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`
            instance.
        :param fields: Limit the resource fields to fetch.`

        :returns: One
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            volume_target matching the name or ID could be found.`
        """
        return self._get_with_fields(
            _volumetarget.VolumeTarget, volume_target, fields=fields
        )

    def update_volume_target(
        self, volume_target: str | _volumetarget.VolumeTarget, **attrs: Any
    ) -> _volumetarget.VolumeTarget:
        """Update a volume_target.

        :param volume_target: Either the ID of a volume_target
            or an instance of
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`.
        :param attrs: The attributes to update on the
            volume_target represented by the ``volume_target`` parameter.

        :returns: The updated volume_target.
        """
        return self._update(_volumetarget.VolumeTarget, volume_target, **attrs)

    def patch_volume_target(
        self,
        volume_target: _volumetarget.VolumeTarget,
        patch: list[dict[str, Any]],
    ) -> _volumetarget.VolumeTarget:
        """Apply a JSON patch to the volume_target.

        :param volume_target: The value can be the ID of a
            volume_target or a
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`
            instance.
        :param patch: JSON patch to apply.

        :returns: The updated volume_target.
        """
        return self._patch(_volumetarget.VolumeTarget, volume_target, patch)

    # TODO(stephenfin): This method should return None
    def delete_volume_target(
        self,
        volume_target: str | _volumetarget.VolumeTarget,
        ignore_missing: bool = True,
    ) -> _volumetarget.VolumeTarget | None:
        """Delete an volume_target.

        :param volume_target: The value can be either the ID of a volume target
            or a
            :class:`~openstack.baremetal.v1.volume_target.VolumeTarget`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the volume_target could not be found.
            When set to ``True``, no exception will be raised when
            attempting to delete a non-existent volume_target.

        :returns: The instance of the volume_target which was deleted.
        """
        return self._delete(
            _volumetarget.VolumeTarget,
            volume_target,
            ignore_missing=ignore_missing,
        )

    # ====== Deploy Templates ======

    def deploy_templates(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_deploytemplates.DeployTemplate, None, None]:
        """Retrieve a generator of deploy_templates.

        :param details: A boolean indicating whether the detailed information
            for every deploy_templates should be returned.
        :param query: Optional query parameters to be sent to
            restrict the deploy_templates to be returned. Available
            parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen deploy template.
              Use the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen deploy template from the
              response as the ``marker`` value in a subsequent limited
              request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of Deploy templates instances.
        """
        if details:
            query['detail'] = True
        return self._list(_deploytemplates.DeployTemplate, **query)

    def create_deploy_template(
        self, **attrs: Any
    ) -> _deploytemplates.DeployTemplate:
        """Create a new deploy_template from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`.

        :returns: The results of deploy_template creation.
        """
        return self._create(_deploytemplates.DeployTemplate, **attrs)

    def update_deploy_template(
        self,
        deploy_template: str | _deploytemplates.DeployTemplate,
        **attrs: Any,
    ) -> _deploytemplates.DeployTemplate:
        """Update a deploy_template.

        :param deploy_template: Either the ID of a deploy_template,
            or an instance of
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`.
        :param attrs: The attributes to update on the deploy_template
            represented by the ``deploy_template`` parameter.

        :returns: The updated deploy_template.
        """
        return self._update(
            _deploytemplates.DeployTemplate, deploy_template, **attrs
        )

    # TODO(stephenfin): This method should return None
    def delete_deploy_template(
        self,
        deploy_template: str | _deploytemplates.DeployTemplate,
        ignore_missing: bool = True,
    ) -> _deploytemplates.DeployTemplate | None:
        """Delete a deploy_template.

        :param deploy_template: The value can be
            either the ID of a deploy_template or a
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`
            instance.
        :param ignore_missing: When set to ``False``,
            an exception:class:`~openstack.exceptions.NotFoundException`
            will be raised when the deploy_template
            could not be found.
            When set to ``True``, no
            exception will be raised when attempting
            to delete a non-existent
            deploy_template.

        :returns: The instance of the deploy_template which was deleted.
        """

        return self._delete(
            _deploytemplates.DeployTemplate,
            deploy_template,
            ignore_missing=ignore_missing,
        )

    def get_deploy_template(
        self,
        deploy_template: str | _deploytemplates.DeployTemplate,
        fields: list[str] | None = None,
    ) -> _deploytemplates.DeployTemplate:
        """Get a specific deployment template.

        :param deploy_template: The value can be the name or ID
            of a deployment template
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`
            instance.

        :param fields: Limit the resource fields to fetch.

        :returns: One
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no deployment template matching the name or
            ID could be found.
        """
        return self._get_with_fields(
            _deploytemplates.DeployTemplate, deploy_template, fields=fields
        )

    @overload
    def find_deploy_template(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _deploytemplates.DeployTemplate: ...

    @overload
    def find_deploy_template(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _deploytemplates.DeployTemplate | None: ...

    def find_deploy_template(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _deploytemplates.DeployTemplate | None:
        """Find a single deployment template.

        :param name_or_id: The name or ID of a deployment template.
        :param ignore_missing: When set to ``False``, an exception of
            :class:`~openstack.exceptions.ResourceNotFound` will be raised
            when the deployment template does not exist.  When set to `True``,
            None will be returned when attempting to find a nonexistent
            deployment template.
        :param details: A boolean indicating whether the detailed information
            for the deployment template should be returned.

        :returns: One
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate` or
            None.
        """
        return self._find(
            _deploytemplates.DeployTemplate,
            name_or_id,
            ignore_missing=ignore_missing,
            details=details,
        )

    def patch_deploy_template(
        self,
        deploy_template: _deploytemplates.DeployTemplate,
        patch: list[dict[str, Any]],
    ) -> _deploytemplates.DeployTemplate:
        """Apply a JSON patch to the deploy_templates.

        :param deploy_templates: The value can be the ID of a
            deploy_template or a
            :class:`~openstack.baremetal.v1.deploy_templates.DeployTemplate`
            instance.

        :param patch: JSON patch to apply.

        :returns: The updated deploy_template.
        """
        return self._patch(
            _deploytemplates.DeployTemplate, deploy_template, patch
        )

    # ====== Runbooks ======

    def runbooks(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_runbooks.Runbook, None, None]:
        """Retrieve a generator of runbooks.

        :param details: A boolean indicating whether the detailed information
            for every runbook should be returned.
        :param query: Optional query parameters to be sent to
            restrict the runbooks to be returned. Available parameters
            include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen runbook. Use
              the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen runbook from the response
              as the ``marker`` value in a subsequent limited request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of Runbooks instances.
        """
        if details:
            query['detail'] = True
        return self._list(_runbooks.Runbook, **query)

    def create_runbook(self, **attrs: Any) -> _runbooks.Runbook:
        """Create a new runbook from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.runbooks.Runbook`.

        :returns: The results of runbook creation.
        """
        return self._create(_runbooks.Runbook, **attrs)

    def update_runbook(
        self, runbook: str | _runbooks.Runbook, **attrs: Any
    ) -> _runbooks.Runbook:
        """Update a runbook.

        :param runbook: Either the ID of a runbook,
            or an instance of
            :class:`~openstack.baremetal.v1.runbooks.Runbook`.
        :param attrs: The attributes to update on the runbook represented by
            the ``runbook`` parameter.

        :returns: The updated runbook.
        """
        return self._update(_runbooks.Runbook, runbook, **attrs)

    # TODO(stephenfin): This method should return None
    def delete_runbook(
        self, runbook: str | _runbooks.Runbook, ignore_missing: bool = True
    ) -> _runbooks.Runbook | None:
        """Delete a runbook.

        :param runbook: The value can be either the ID of a runbook or a
            :class:`~openstack.baremetal.v1.runbooks.Runbook`
            instance.
        :param ignore_missing: When set to ``False``,
            an exception:class:`~openstack.exceptions.NotFoundException`
            will be raised when the runbook could not be found.
            When set to ``True``, no exception will be raised when attempting
            to delete a non-existent runbook.

        :returns: The instance of the runbook which was deleted.
        """

        return self._delete(
            _runbooks.Runbook,
            runbook,
            ignore_missing=ignore_missing,
        )

    def get_runbook(
        self,
        runbook: str | _runbooks.Runbook,
        fields: list[str] | None = None,
    ) -> _runbooks.Runbook:
        """Get a specific runbook.

        :param runbook: The value can be the name or ID
            of a runbook
            :class:`~openstack.baremetal.v1.runbooks.Runbook`
            instance.

        :param fields: Limit the resource fields to fetch.

        :returns: One
            :class:`~openstack.baremetal.v1.runbooks.Runbook`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no runbook matching the name or ID could be found.
        """
        return self._get_with_fields(_runbooks.Runbook, runbook, fields=fields)

    def patch_runbook(
        self, runbook: _runbooks.Runbook, patch: list[dict[str, Any]]
    ) -> _runbooks.Runbook:
        """Apply a JSON patch to the runbook.

        :param runbooks: The value can be the ID of a
            runbook or a :class:`~openstack.baremetal.v1.runbooks.Runbook`
            instance.
        :param patch: JSON patch to apply.

        :returns: The updated runbook.
        """
        return self._patch(_runbooks.Runbook, runbook, patch)

    def add_runbook_trait(
        self, runbook: str | _runbooks.Runbook, trait: str
    ) -> None:
        """Add a trait to a runbook.

        :param runbook: The value can be the ID of a runbook or a
            :class:`~openstack.baremetal.v1.runbooks.Runbook` instance.
        :param trait: trait to add to the runbook.
        :returns: ``None``
        """
        res = self._get_resource(_runbooks.Runbook, runbook)
        return res.add_trait(self, trait)

    def remove_runbook_trait(
        self, runbook: str | _runbooks.Runbook, trait: str
    ) -> None:
        """Remove a trait from a runbook.

        Removing a trait the runbook does not have is a no-op on the server
        side.

        :param runbook: The value can be the ID of a runbook or a
            :class:`~openstack.baremetal.v1.runbooks.Runbook` instance.
        :param trait: trait to remove from the runbook.
        :returns: ``None``
        """
        res = self._get_resource(_runbooks.Runbook, runbook)
        return res.remove_trait(self, trait)

    def set_runbook_traits(
        self, runbook: str | _runbooks.Runbook, traits: list[str]
    ) -> None:
        """Set traits for a runbook.

        Removes any existing traits and adds the traits passed in to this
        method. Pass an empty list to remove all traits.

        :param runbook: The value can be the ID of a runbook or a
            :class:`~openstack.baremetal.v1.runbooks.Runbook` instance.
        :param traits: list of traits to set on the runbook.
        :returns: ``None``
        """
        res = self._get_resource(_runbooks.Runbook, runbook)
        return res.set_traits(self, traits)

    # ====== Conductors ======

    def conductors(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_conductor.Conductor, None, None]:
        """Retrieve a generator of conductors.

        :param details: A boolean indicating whether the detailed
            information for every conductor should be returned.
        :param query: Optional query parameters to be sent to
            restrict the conductors to be returned. Available parameters
            include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the hostname of the last-seen conductor.
              Use the ``limit`` parameter to make an initial limited request
              and use the hostname of the last-seen conductor from the
              response as the ``marker`` value in a subsequent limited
              request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of conductor instances.
        """
        if details:
            query['detail'] = True
        return self._list(_conductor.Conductor, **query)

    # NOTE(stephenfin): There is no 'find_conductor' since conductors are
    # identified by the host name, not an arbitrary UUID, meaning
    # 'find_conductor' would be identical to 'get_conductor'

    def get_conductor(
        self,
        conductor: str | _conductor.Conductor,
        fields: list[str] | None = None,
    ) -> _conductor.Conductor:
        """Get a specific conductor.

        :param conductor: The value can be the name of a conductor or a
            :class:`~openstack.baremetal.v1.conductor.Conductor` instance.

        :returns: One :class:`~openstack.baremetal.v1.conductor.Conductor`

        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            conductor matching the name could be found.
        """
        return self._get_with_fields(
            _conductor.Conductor, conductor, fields=fields
        )

    # ========== Shards ==========

    def shards(self) -> Generator[_shard.Shard, None, None]:
        """Retrieve a generator of shards.

        Shards are not separate resources, but a summary of the ``shard``
        values set on nodes, each with the number of nodes using it.

        :returns: A generator of :class:`~openstack.baremetal.v1.shard.Shard`
            instances.
        :raises: :class:`~openstack.exceptions.NotSupported` if the server
            does not support API microversion 1.82.
        """
        return self._list(_shard.Shard, paginated=False)

    # ====== Utilities ======

    def wait_for_status(
        self,
        res: resource.ResourceT,
        status: str,
        failures: list[str] | None = None,
        interval: float | None = 2,
        wait: int | None = None,
        attribute: str = 'status',
        callback: Callable[[int], None] | None = None,
    ) -> resource.ResourceT:
        """Wait for the resource to be in a particular status.

        :param session: The session to use for making this request.
        :param resource: The resource to wait on to reach the status. The
            resource must have a status attribute specified via ``attribute``.
        :param status: Desired status of the resource.
        :param failures: Statuses that would indicate the transition
            failed such as 'ERROR'. Defaults to ['ERROR'].
        :param interval: Number of seconds to wait between checks.
        :param wait: Maximum number of seconds to wait for transition.
            Set to ``None`` to wait forever.
        :param attribute: Name of the resource attribute that contains the
            status.
        :param callback: A callback function. This will be called with a single
            value, progress. This is API specific but is generally a percentage
            value from 0-100.

        :returns: The updated resource.
        :raises: :class:`~openstack.exceptions.ResourceTimeout` if the
            transition to status failed to occur in ``wait`` seconds.
        :raises: :class:`~openstack.exceptions.ResourceFailure` if the resource
            transitioned to one of the states in ``failures``.
        :raises: :class:`~AttributeError` if the resource does not have a
            ``status`` attribute
        """
        return resource.wait_for_status(
            self, res, status, failures, interval, wait, attribute, callback
        )

    def wait_for_delete(
        self,
        res: resource.ResourceT,
        interval: float | None = 2,
        wait: int | None = 120,
        callback: Callable[[int], None] | None = None,
    ) -> resource.ResourceT:
        """Wait for a resource to be deleted.

        :param res: The resource to wait on to be deleted.
        :param interval: Number of seconds to wait before to consecutive
            checks.
        :param wait: Maximum number of seconds to wait before the change.
        :param callback: A callback function. This will be called with a single
            value, progress, which is a percentage value from 0-100.

        :returns: The resource is returned on success.
        :raises: :class:`~openstack.exceptions.ResourceTimeout` if transition
            to delete failed to occur in the specified seconds.
        """
        return resource.wait_for_delete(self, res, interval, wait, callback)

    # ====== Inspection Rules ======

    def inspection_rules(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_inspectionrules.InspectionRule, None, None]:
        """Retrieve a generator of inspection rules.

        :param details: A boolean indicating whether the detailed
            information for every inspection rule should be returned.
        :param query: Optional query parameters to be sent to
            restrict the inspection rules to be returned. Available
            parameters include:

            * ``fields``: A list containing one or more fields to be returned
              in the response. This may lead to some performance gain
              because other fields of the resource are not refreshed.
            * ``limit``: Requests at most the specified number of items be
              returned from the query.
            * ``marker``: Specifies the ID of the last-seen inspection rule.
              Use the ``limit`` parameter to make an initial limited request
              and use the ID of the last-seen inspection rule from the
              response as the ``marker`` value in a subsequent limited
              request.
            * ``sort_dir``: Sorts the response in the requested direction.
              A valid value is ``asc`` (ascending) or ``desc``
              (descending). Default is ``asc``.
            * ``sort_key``: Sorts the response by this attribute. Default
              is ``id``. Only a single sort key is supported.

        :returns: A generator of InspectionRule instances.
        """
        if details:
            query['detail'] = True
        return self._list(_inspectionrules.InspectionRule, **query)

    def create_inspection_rule(
        self, **attrs: Any
    ) -> _inspectionrules.InspectionRule:
        """Create a new inspection rule from attributes.

        :param attrs: Keyword arguments that will be used to create a
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`.

        :returns: The results of inspection rule creation.
        """
        return self._create(_inspectionrules.InspectionRule, **attrs)

    def get_inspection_rule(
        self,
        inspection_rule: str | _inspectionrules.InspectionRule,
        fields: list[str] | None = None,
    ) -> _inspectionrules.InspectionRule:
        """Get a specific inspection rule.

        :param inspection_rule: The ID of an inspection rule
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`
            instance.

        :param fields: Limit the resource fields to fetch.

        :returns: One
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            inspection rule matching the ID could be found.
        """
        return self._get_with_fields(
            _inspectionrules.InspectionRule, inspection_rule, fields=fields
        )

    def update_inspection_rule(
        self,
        inspection_rule: str | _inspectionrules.InspectionRule,
        **attrs: Any,
    ) -> _inspectionrules.InspectionRule:
        """Update an inspection rule.

        :param inspection_rule: Either the ID of an inspection rule
            or an instance of
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`.
        :param attrs: The attributes to update on the
            inspection rule represented by the ``inspection_rule`` parameter.

        :returns: The updated inspection rule.
        """
        return self._update(
            _inspectionrules.InspectionRule, inspection_rule, **attrs
        )

    # TODO(stephenfin): This method should return None
    def delete_inspection_rule(
        self,
        inspection_rule: str | _inspectionrules.InspectionRule,
        ignore_missing: bool = True,
    ) -> _inspectionrules.InspectionRule | None:
        """Delete an inspection rule.

        :param inspection_rule: The value can be either the ID of an
            inspection rule or a
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`
            instance.
        :param ignore_missing: When set to ``False``, an exception
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the inspection rule could not be found.
            When set to ``True``, no exception will be raised when
            attempting to delete a non-existent inspection rule.

        :returns: The instance of the inspection rule which was deleted.
        """
        return self._delete(
            _inspectionrules.InspectionRule,
            inspection_rule,
            ignore_missing=ignore_missing,
        )

    def patch_inspection_rule(
        self,
        inspection_rule: _inspectionrules.InspectionRule,
        patch: list[dict[str, Any]],
    ) -> _inspectionrules.InspectionRule:
        """Apply a JSON patch to the inspection rule.

        :param inspection_rule: The value can be the ID of a
            inspection_rule or a
            :class:`~openstack.baremetal.v1.inspection_rules.InspectionRule`
            instance.
        :param patch: JSON patch to apply.

        :returns: The updated inspection rule.
        """
        return self._patch(
            _inspectionrules.InspectionRule, inspection_rule, patch
        )

    # ====== Node History ======

    def history_events(
        self,
        node: str | _node.Node,
        *,
        details: bool = False,
        **query: Any,
    ) -> Generator[_history.History, None, None]:
        """Retrieve a generator of histories for a node

        :param node: The ID or UUID of the node, or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param details: A boolean indicating whether the detailed information
            for each history event should be returned.
        :param query: Optional query parameters to be sent to limit the
            resources being returned.
        :returns: A generator of history events.
        """
        if details:
            query['detail'] = True
        res = self._get_resource(_node.Node, node)
        return self._list(_history.History, node_id=res.id, **query)

    def get_history_event(
        self,
        node: str | _node.Node,
        history: str | _history.History,
    ) -> _history.History:
        """Get a specific history event

        :param node: The ID or UUID of the node, or a
            :class:`~openstack.baremetal.v1.node.Node` instance.
        :param history: The ID of the history event, or a
            :class:`~openstack.baremetal.v1.history.History` instance.
        :returns: One history event.
        """
        res = self._get_resource(_node.Node, node)
        return self._get(_history.History, history, node_id=res.id)
