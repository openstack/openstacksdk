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

from collections.abc import Callable, Generator, Iterable, Sequence
import datetime
import queue
from typing import Any, ClassVar, Literal, TypeVar, cast, overload
import warnings

from openstack._utils import renamed_param
from openstack.block_storage.v3 import volume as _volume
from openstack.compute.v2 import aggregate as _aggregate
from openstack.compute.v2 import availability_zone
from openstack.compute.v2 import console_auth_token as _console_auth_token
from openstack.compute.v2 import extension
from openstack.compute.v2 import flavor as _flavor
from openstack.compute.v2 import hypervisor as _hypervisor
from openstack.compute.v2 import image as _image
from openstack.compute.v2 import keypair as _keypair
from openstack.compute.v2 import limits
from openstack.compute.v2 import migration as _migration
from openstack.compute.v2 import quota_class_set as _quota_class_set
from openstack.compute.v2 import quota_set as _quota_set
from openstack.compute.v2 import server as _server
from openstack.compute.v2 import server_action as _server_action
from openstack.compute.v2 import server_diagnostics as _server_diagnostics
from openstack.compute.v2 import server_external_event as _server_event
from openstack.compute.v2 import server_group as _server_group
from openstack.compute.v2 import server_interface as _server_interface
from openstack.compute.v2 import server_ip
from openstack.compute.v2 import server_migration as _server_migration
from openstack.compute.v2 import server_remote_console as _src
from openstack.compute.v2 import server_share as _server_share
from openstack.compute.v2 import service as _service
from openstack.compute.v2 import usage as _usage
from openstack.compute.v2 import volume_attachment as _volume_attachment
from openstack import exceptions
from openstack.identity.v3 import project as _project
from openstack.identity.v3 import user as _user
from openstack.image.v2 import image as _image_v2
from openstack.network.v2 import network as _network
from openstack.network.v2 import security_group as _sg
from openstack import proxy
from openstack import resource
from openstack.types import UNSET
from openstack import utils
from openstack import warnings as os_warnings

_RT = TypeVar('_RT', bound=resource.Resource)


class Proxy(proxy.Proxy):
    api_version: ClassVar[Literal['2']] = '2'

    _resource_registry = {
        "aggregate": _aggregate.Aggregate,
        "availability_zone": availability_zone.AvailabilityZone,
        "extension": extension.Extension,
        "flavor": _flavor.Flavor,
        "hypervisor": _hypervisor.Hypervisor,
        "image": _image.Image,
        "keypair": _keypair.Keypair,
        "limits": limits.Limits,
        "migration": _migration.Migration,
        "os_console_auth_token": _console_auth_token.ConsoleAuthToken,
        "quota_class_set": _quota_class_set.QuotaClassSet,
        "quota_set": _quota_set.QuotaSet,
        "server": _server.Server,
        "server_action": _server_action.ServerAction,
        "server_diagnostics": _server_diagnostics.ServerDiagnostics,
        "server_event": _server_event.ServerExternalEvent,
        "server_group": _server_group.ServerGroup,
        "server_interface": _server_interface.ServerInterface,
        "server_ip": server_ip.ServerIP,
        "server_migration": _server_migration.ServerMigration,
        "server_remote_console": _src.ServerRemoteConsole,
        "server_share": _server_share.ShareMapping,
        "service": _service.Service,
        "usage": _usage.Usage,
        "volume_attachment": _volume_attachment.VolumeAttachment,
    }

    # ====== Extensions ======

    @overload
    def find_extension(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
    ) -> extension.Extension: ...

    @overload
    def find_extension(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> extension.Extension | None: ...

    def find_extension(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> extension.Extension | None:
        """Find a single extension

        :param name_or_id: The name or ID of an extension.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the resource does not exist.
            When set to ``True``, None will be returned when
            attempting to find a nonexistent resource.

        :returns: One :class:`~openstack.compute.v2.extension.Extension` or
            None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        return self._find(
            extension.Extension,
            name_or_id,
            ignore_missing=ignore_missing,
        )

    def extensions(self) -> Generator[extension.Extension, None, None]:
        """Retrieve a generator of extensions

        :returns: A generator of extension instances.
        """
        return self._list(extension.Extension)

    # ====== Flavors ======

    # TODO(stephenfin): Drop 'query' parameter or apply it consistently
    @overload
    def find_flavor(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        get_extra_specs: bool = False,
        **query: Any,
    ) -> _flavor.Flavor: ...

    @overload
    def find_flavor(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        get_extra_specs: bool = False,
        **query: Any,
    ) -> _flavor.Flavor | None: ...

    def find_flavor(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        get_extra_specs: bool = False,
        **query: Any,
    ) -> _flavor.Flavor | None:
        """Find a single flavor

        :param name_or_id: The name or ID of a flavor.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist.  When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.
        :param get_extra_specs: When set to ``True`` and extra_specs not
            present in the response will invoke additional API call to fetch
            extra_specs.
        :param query: Optional query parameters to be sent to limit
            the flavors being returned.

        :returns: One :class:`~openstack.compute.v2.flavor.Flavor` or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        flavor = self._find(
            _flavor.Flavor,
            name_or_id,
            ignore_missing=ignore_missing,
            **query,
        )
        if flavor and get_extra_specs and not flavor.extra_specs:
            flavor = flavor.fetch_extra_specs(self)
        return flavor

    def create_flavor(self, **attrs: Any) -> _flavor.Flavor:
        """Create a new flavor from attributes

        :param attrs: Keyword arguments which will be used to create
            a :class:`~openstack.compute.v2.flavor.Flavor`,
            comprised of the properties on the Flavor class.

        :returns: The results of flavor creation
        """
        return self._create(_flavor.Flavor, **attrs)

    def delete_flavor(
        self, flavor: str | _flavor.Flavor, ignore_missing: bool = True
    ) -> None:
        """Delete a flavor

        :param flavor: The value can be either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the flavor does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent flavor.

        :returns: ``None``
        """
        self._delete(_flavor.Flavor, flavor, ignore_missing=ignore_missing)

    def update_flavor(
        self,
        flavor: str | _flavor.Flavor,
        **attrs: Any,
    ) -> _flavor.Flavor:
        """Update a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param attrs: The attributes to update on the flavor represented
            by ``flavor``.

        :returns: The updated flavor
        """
        return self._update(_flavor.Flavor, flavor, **attrs)

    def get_flavor(
        self,
        flavor: str | _flavor.Flavor,
        get_extra_specs: bool = False,
    ) -> _flavor.Flavor:
        """Get a single flavor

        :param flavor: The value can be the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param get_extra_specs: When set to ``True`` and extra_specs not
            present in the response will invoke additional API call to fetch
            extra_specs.

        :returns: One :class:`~openstack.compute.v2.flavor.Flavor`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        flavor = self._get(_flavor.Flavor, flavor)
        if get_extra_specs and not flavor.extra_specs:
            flavor = flavor.fetch_extra_specs(self)
        return flavor

    def flavors(
        self,
        details: bool = True,
        get_extra_specs: bool = False,
        **query: Any,
    ) -> Generator[_flavor.Flavor, None, None]:
        """Return a generator of flavors

        :param details: When ``True``, returns
            :class:`~openstack.compute.v2.flavor.Flavor` objects,
            with additional attributes filled.
        :param get_extra_specs: When set to ``True`` and extra_specs not
            present in the response will invoke additional API call to fetch
            extra_specs.
        :param query: Optional query parameters to be sent to limit
            the flavors being returned.

        :returns: A generator of flavor objects
        """
        base_path = '/flavors/detail' if details else '/flavors'
        for flv in self._list(_flavor.Flavor, base_path=base_path, **query):
            if get_extra_specs and not flv.extra_specs:
                flv = flv.fetch_extra_specs(self)
            yield flv

    def flavor_add_tenant_access(
        self, flavor: str | _flavor.Flavor, tenant: str
    ) -> None:
        """Adds tenant/project access to flavor.

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param tenant: The UUID of the tenant.

        :returns: None
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        flavor.add_tenant_access(self, tenant)

    def flavor_remove_tenant_access(
        self, flavor: str | _flavor.Flavor, tenant: str
    ) -> None:
        """Removes tenant/project access to flavor.

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param tenant: The UUID of the tenant.

        :returns: None
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        flavor.remove_tenant_access(self, tenant)

    def get_flavor_access(
        self, flavor: str | _flavor.Flavor
    ) -> list[dict[str, Any]]:
        """Lists tenants who have access to private flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.

        :returns: List of dicts with flavor_id and tenant_id attributes.
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        return flavor.get_access(self)

    def fetch_flavor_extra_specs(
        self, flavor: str | _flavor.Flavor
    ) -> _flavor.Flavor:
        """Lists Extra Specs of a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.

        :returns: One :class:`~openstack.compute.v2.flavor.Flavor`
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        return flavor.fetch_extra_specs(self)

    def create_flavor_extra_specs(
        self,
        flavor: str | _flavor.Flavor,
        extra_specs: dict[str, Any],
    ) -> _flavor.Flavor:
        """Lists Extra Specs of a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param extra_specs: dict of extra specs

        :returns: One :class:`~openstack.compute.v2.flavor.Flavor`
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        return flavor.create_extra_specs(self, specs=extra_specs)

    def get_flavor_extra_specs_property(
        self, flavor: str | _flavor.Flavor, prop: str
    ) -> str | None:
        """Get specific Extra Spec property of a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param prop: Property name.

        :returns: String value of the requested property.
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        return flavor.get_extra_specs_property(self, prop)

    def update_flavor_extra_specs_property(
        self,
        flavor: str | _flavor.Flavor,
        prop: str,
        val: str,
    ) -> str | None:
        """Update specific Extra Spec property of a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param prop: Property name.
        :param val: Property value.

        :returns: String value of the requested property.
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        return flavor.update_extra_specs_property(self, prop, val)

    def delete_flavor_extra_specs_property(
        self,
        flavor: str | _flavor.Flavor,
        prop: str,
        ignore_missing: bool = True,
    ) -> None:
        """Delete specific Extra Spec property of a flavor

        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param prop: Property name.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the flavor or extra spec does not exist. When set to ``True``,
            no exception will be set when attempting to delete a nonexistent
            flavor extra spec.

        :returns: None
        """
        flavor = self._get_resource(_flavor.Flavor, flavor)
        try:
            flavor.delete_extra_specs_property(self, prop)
        except exceptions.NotFoundException:
            if not ignore_missing:
                raise

    # ====== Server External Events ======

    def create_server_external_events(
        self, events: list[dict[str, Any]]
    ) -> Generator[_server_event.ServerExternalEvent, None, None]:
        """Create one or more server external events.

        .. warning::
            This API is intended for inter-service communication only
            (e.g. Neutron, Cyborg notifying Nova about events).

        :param events: List of dicts, each containing event attributes
            (name, server_uuid, status, tag).
        :returns: A generator of :class:`~openstack.compute.v2.
                  server_external_event.ServerExternalEvent`
        """
        return self._bulk_create(_server_event.ServerExternalEvent, events)

    # ====== Aggregates ======

    def aggregates(
        self,
        **query: Any,
    ) -> Generator[_aggregate.Aggregate, None, None]:
        """Return a generator of aggregate

        :param query: Optional query parameters to be sent to limit
            the aggregates being returned.

        :returns: A generator of aggregate
        """
        return self._list(_aggregate.Aggregate, **query)

    def get_aggregate(
        self, aggregate: str | _aggregate.Aggregate
    ) -> _aggregate.Aggregate:
        """Get a single host aggregate

        :param aggregate: The value can be the ID of an aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate` instance.

        :returns: One :class:`~openstack.compute.v2.aggregate.Aggregate`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        return self._get(_aggregate.Aggregate, aggregate)

    @overload
    def find_aggregate(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
    ) -> _aggregate.Aggregate: ...

    @overload
    def find_aggregate(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> _aggregate.Aggregate | None: ...

    def find_aggregate(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> _aggregate.Aggregate | None:
        """Find a single aggregate

        :param name_or_id: The name or ID of an aggregate.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist.  When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.

        :returns: One :class:`~openstack.compute.v2.aggregate.Aggregate`
            or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        return self._find(
            _aggregate.Aggregate,
            name_or_id,
            ignore_missing=ignore_missing,
        )

    def create_aggregate(self, **attrs: Any) -> _aggregate.Aggregate:
        """Create a new host aggregate from attributes

        :param attrs: Keyword arguments which will be used to create a
            :class:`~openstack.compute.v2.aggregate.Aggregate`,
            comprised of the properties on the Aggregate class.

        :returns: The results of aggregate creation
        """
        return self._create(_aggregate.Aggregate, **attrs)

    def update_aggregate(
        self,
        aggregate: str | _aggregate.Aggregate,
        **attrs: Any,
    ) -> _aggregate.Aggregate:
        """Update a host aggregate

        :param server: Either the ID of a host aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate` instance.
        :param attrs: The attributes to update on the aggregate represented
            by ``aggregate``.

        :returns: The updated aggregate
        """
        return self._update(_aggregate.Aggregate, aggregate, **attrs)

    def delete_aggregate(
        self,
        aggregate: str | _aggregate.Aggregate,
        ignore_missing: bool = True,
    ) -> None:
        """Delete a host aggregate

        :param aggregate: The value can be either the ID of an aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate`
            instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the aggregate does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent aggregate.

        :returns: ``None``
        """
        self._delete(
            _aggregate.Aggregate,
            aggregate,
            ignore_missing=ignore_missing,
        )

    def add_host_to_aggregate(
        self, aggregate: str | _aggregate.Aggregate, host: str
    ) -> _aggregate.Aggregate:
        """Adds a host to an aggregate

        :param aggregate: Either the ID of a aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate`
            instance.
        :param host: The host to add to the aggregate

        :returns: One :class:`~openstack.compute.v2.aggregate.Aggregate`
        """
        aggregate = self._get_resource(_aggregate.Aggregate, aggregate)
        return aggregate.add_host(self, host)

    def remove_host_from_aggregate(
        self, aggregate: str | _aggregate.Aggregate, host: str
    ) -> _aggregate.Aggregate:
        """Removes a host from an aggregate

        :param aggregate: Either the ID of a aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate`
            instance.
        :param host: The host to remove from the aggregate

        :returns: One :class:`~openstack.compute.v2.aggregate.Aggregate`
        """
        aggregate = self._get_resource(_aggregate.Aggregate, aggregate)
        return aggregate.remove_host(self, host)

    # TODO(stephenfin): Drop metadata and rename kwargs to metadata in 5.0
    def set_aggregate_metadata(
        self,
        aggregate: str | _aggregate.Aggregate,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> _aggregate.Aggregate:
        """Creates or replaces metadata for an aggregate

        :param aggregate: Either the ID of a aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate`
            instance.
        :param metadata: Metadata key and value pairs. The maximum size for
            each metadata key and value pair is 255 bytes.

        :returns: One :class:`~openstack.compute.v2.aggregate.Aggregate`
        """
        if metadata:
            if kwargs:
                raise ValueError(
                    'metadata can only be passed via args or kwargs: not both'
                )
            warnings.warn(
                "Passing metadata as a mapping is deprecated; pass them as "
                "kwargs instead.",
                os_warnings.RemovedInSDK50Warning,
            )
        else:
            metadata = kwargs
        aggregate = self._get_resource(_aggregate.Aggregate, aggregate)
        return aggregate.set_metadata(self, metadata=metadata)

    def aggregate_precache_images(
        self,
        aggregate: str | _aggregate.Aggregate,
        images: str | list[str],
    ) -> None:
        """Requests image precaching on an aggregate

        :param aggregate: Either the ID of a aggregate or a
            :class:`~openstack.compute.v2.aggregate.Aggregate` instance.
        :param images: Single image id or list of image ids.

        :returns: ``None``
        """
        aggregate = self._get_resource(_aggregate.Aggregate, aggregate)
        # We need to ensure we pass list of image IDs
        if isinstance(images, str):
            images = [images]
        image_data = []
        for img in images:
            image_data.append({'id': img})
        aggregate.precache_images(self, image_data)

    # ====== Images ======

    def delete_image(
        self, image: str | _image.Image, ignore_missing: bool = True
    ) -> None:
        """Delete an image

        :param image: The value can be either the ID of an image or a
            :class:`~openstack.compute.v2.image.Image` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the image does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent image.

        :returns: ``None``
        """
        warnings.warn(
            'This API is a proxy to the image service and has been '
            'deprecated; use the image service proxy API instead',
            os_warnings.OpenStackDeprecationWarning,
        )
        self._delete(_image.Image, image, ignore_missing=ignore_missing)

    # NOTE(stephenfin): We haven't added 'details' support here since this
    # method is deprecated
    @overload
    def find_image(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
    ) -> _image.Image: ...

    @overload
    def find_image(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> _image.Image | None: ...

    def find_image(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
    ) -> _image.Image | None:
        """Find a single image

        :param name_or_id: The name or ID of a image.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the resource does not exist.
            When set to ``True``, None will be returned when
            attempting to find a nonexistent resource.

        :returns: One :class:`~openstack.compute.v2.image.Image` or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        warnings.warn(
            'This API is a proxy to the image service and has been '
            'deprecated; use the image service proxy API instead',
            os_warnings.OpenStackDeprecationWarning,
        )
        return self._find(
            _image.Image,
            name_or_id,
            ignore_missing=ignore_missing,
        )

    def get_image(self, image: str | _image.Image) -> _image.Image:
        """Get a single image

        :param image: The value can be the ID of an image or a
            :class:`~openstack.compute.v2.image.Image` instance.

        :returns: One :class:`~openstack.compute.v2.image.Image`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        warnings.warn(
            'This API is a proxy to the image service and has been '
            'deprecated; use the image service proxy API instead',
            os_warnings.OpenStackDeprecationWarning,
        )
        return self._get(_image.Image, image)

    def images(
        self,
        details: bool = True,
        **query: Any,
    ) -> Generator[_image.Image, None, None]:
        """Return a generator of images

        :param details: When ``True``, returns
            :class:`~openstack.compute.v2.image.Image` objects with all
            available properties, otherwise only basic properties are returned.
            *Default: ``True``*
        :param query: Optional query parameters to be sent to limit
            the resources being returned.

        :returns: A generator of image objects
        """
        warnings.warn(
            'This API is a proxy to the image service and has been '
            'deprecated; use the image service proxy API instead',
            os_warnings.OpenStackDeprecationWarning,
        )
        base_path = '/images/detail' if details else None
        return self._list(_image.Image, base_path=base_path, **query)

    def _get_base_resource(self, res: str | _RT, base: type[_RT]) -> _RT:
        # Metadata calls for Image and Server can work for both those
        # resources but also ImageDetail and ServerDetail. If we get
        # either class, use it, otherwise create an instance of the base.
        if isinstance(res, base):
            return res
        else:
            return base(id=res)

    def fetch_image_metadata(self, image: str | _image.Image) -> _image.Image:
        """Return a dictionary of metadata for an image

        :param image: Either the ID of an image or a
            :class:`~openstack.compute.v2.image.Image` instance.

        :returns: A :class:`~openstack.compute.v2.image.Image` with only the
            image's metadata.
        """
        res = self._get_base_resource(image, _image.Image)
        return res.fetch_metadata(self)

    # TODO(stephenfin): Remove in 5.0
    def get_image_metadata(self, image: str | _image.Image) -> _image.Image:
        """Return a dictionary of metadata for an image

        .. deprecated:: 4.14.0
            Use :meth:`fetch_image_metadata` instead.
        """
        warnings.warn(
            "The 'get_image_metadata' method is deprecated; use "
            "'fetch_image_metadata' instead.",
            os_warnings.RemovedInSDK50Warning,
        )
        return self.fetch_image_metadata(image)

    def set_image_metadata(
        self, image: str | _image.Image, **metadata: Any
    ) -> _image.Image:
        """Update metadata for an image

        :param image: Either the ID of an image or a
            :class:`~openstack.compute.v2.image.Image` instance.
        :param metadata: Key/value pairs to be updated in the image's metadata.
            No other metadata is modified by this call.

        :returns: A :class:`~openstack.compute.v2.image.Image` with only the
            image's metadata.
        """
        res = self._get_base_resource(image, _image.Image)
        return res.set_metadata(self, metadata=metadata)

    def delete_image_metadata(
        self,
        image: str | _image.Image,
        keys: Iterable[str] | None = None,
    ) -> None:
        """Delete metadata for an image

        Note: This method will do a HTTP DELETE request for every key in keys.

        :param image: Either the ID of an image or a
            :class:`~openstack.compute.v2.image.Image` instance.
        :param keys: The keys to delete. If omitted, all metadata is removed.

        :returns: ``None``
        """
        res = self._get_base_resource(image, _image.Image)
        if keys is not None:
            # Use a set snapshot to avoid "changed during iteration" errors
            for key in set(keys):
                res.delete_metadata_item(self, key)
        else:
            res.delete_metadata(self)

    # ====== Keypairs ======

    def create_keypair(self, **attrs: Any) -> _keypair.Keypair:
        """Create a new keypair from attributes

        :param attrs: Keyword arguments which will be used to create
            a :class:`~openstack.compute.v2.keypair.Keypair`,
            comprised of the properties on the Keypair class.

        :returns: The results of keypair creation
        """
        return self._create(_keypair.Keypair, **attrs)

    def delete_keypair(
        self,
        keypair: str | _keypair.Keypair,
        ignore_missing: bool = True,
        user_id: str | None = None,
    ) -> None:
        """Delete a keypair

        :param keypair: The value can be either the ID of a keypair or a
            :class:`~openstack.compute.v2.keypair.Keypair` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the keypair does not exist.  When set to ``True``, no
            exception will be set when attempting to delete a nonexistent
            keypair.
        :param user_id: Optional user_id owning the keypair

        :returns: ``None``
        """
        self._delete(
            _keypair.Keypair,
            keypair,
            ignore_missing=ignore_missing,
            params={'user_id': user_id} if user_id else None,
        )

    def get_keypair(
        self,
        keypair: str | _keypair.Keypair,
        user_id: str | None = None,
    ) -> _keypair.Keypair:
        """Get a single keypair

        :param keypair: The value can be the ID of a keypair or a
            :class:`~openstack.compute.v2.keypair.Keypair` instance.
        :param user_id: Optional user_id owning the keypair

        :returns: One :class:`~openstack.compute.v2.keypair.Keypair`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        # NOTE(gtema): it is necessary to overload normal logic since query
        # parameters are not properly respected in typical fetch case
        res = self._get_resource(_keypair.Keypair, keypair)

        get_params: dict[str, Any] = {'user_id': user_id} if user_id else {}
        return res.fetch(
            self, error_message=f"No Keypair found for {keypair}", **get_params
        )

    @overload
    def find_keypair(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        user_id: str | None = None,
    ) -> _keypair.Keypair: ...

    @overload
    def find_keypair(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        user_id: str | None = None,
    ) -> _keypair.Keypair | None: ...

    def find_keypair(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        user_id: str | None = None,
    ) -> _keypair.Keypair | None:
        """Find a single keypair

        :param name_or_id: The name or ID of a keypair.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist.  When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.
        :param user_id: Optional user_id owning the keypair

        :returns: One :class:`~openstack.compute.v2.keypair.Keypair` or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        attrs = {'user_id': user_id} if user_id else {}
        return self._find(
            _keypair.Keypair,
            name_or_id,
            ignore_missing=ignore_missing,
            **attrs,
        )

    def keypairs(
        self,
        **query: Any,
    ) -> Generator[_keypair.Keypair, None, None]:
        """Return a generator of keypairs

        :param query: Optional query parameters to be sent to limit
            the resources being returned.
        :returns: A generator of keypair objects
        """
        return self._list(_keypair.Keypair, **query)

    # ====== Limits ======

    def get_limits(self, **query: Any) -> limits.Limits:
        """Retrieve limits that are applied to the project's account

        :returns: A Limits object, including both
            :class:`~openstack.compute.v2.limits.AbsoluteLimits` and
            :class:`~openstack.compute.v2.limits.RateLimits`
        """
        res = self._get_resource(limits.Limits, None)
        return res.fetch(self, **query)

    # ====== Servers ======

    def create_server(self, **attrs: Any) -> _server.Server:
        """Create a new server from attributes

        :param attrs: Keyword arguments which will be used to create
            a :class:`~openstack.compute.v2.server.Server`,
            comprised of the properties on the Server class.

        :returns: The results of server creation
        """
        return self._create(_server.Server, **attrs)

    def delete_server(
        self,
        server: str | _server.Server,
        ignore_missing: bool = True,
        force: bool = False,
    ) -> None:
        """Delete a server

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the server does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent server
        :param force: When set to ``True``, the server deletion will be
            forced immediately.

        :returns: ``None``
        """
        if force:
            server = self._get_resource(_server.Server, server)
            server.force_delete(self)
        else:
            self._delete(_server.Server, server, ignore_missing=ignore_missing)

    @overload
    def find_server(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
        all_projects: bool = False,
    ) -> _server.Server: ...

    @overload
    def find_server(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
        all_projects: bool = False,
    ) -> _server.Server | None: ...

    def find_server(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
        all_projects: bool = False,
    ) -> _server.Server | None:
        """Find a single server

        :param name_or_id: The name or ID of a server.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist. When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.
        :param details: When set to ``False``
            instances with only basic data will be returned. The default,
            ``True``, will cause instances with full data to be returned.
        :param all_projects: When set to ``True``, search for server
            by name across all projects. Note that this will likely result in a
            higher chance of duplicates. Admin-only by default.

        :returns: One :class:`~openstack.compute.v2.server.Server` or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        query = {}
        if all_projects:
            query['all_projects'] = True
        list_base_path = '/servers/detail' if details else None
        return self._find(
            _server.Server,
            name_or_id,
            ignore_missing=ignore_missing,
            list_base_path=list_base_path,
            **query,
        )

    def get_server(self, server: str | _server.Server) -> _server.Server:
        """Get a single server

        :param server: The value can be the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: One :class:`~openstack.compute.v2.server.Server`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        return self._get(_server.Server, server)

    def servers(
        self,
        details: bool = True,
        all_projects: bool = False,
        **query: Any,
    ) -> Generator[_server.Server, None, None]:
        """Retrieve a generator of servers

        :param details: When set to ``False``
            instances with only basic data will be returned. The default,
            ``True``, will cause instances with full data to be returned.
        :param all_projects: When set to ``True``, lists servers from all
            projects. Admin-only by default.
        :param query: Optional query parameters to be sent to limit
            the servers being returned. Available parameters can be seen
            under https://docs.openstack.org/api-ref/compute/#list-servers

        :returns: A generator of server instances.
        """
        if all_projects:
            query['all_projects'] = True
        base_path = '/servers/detail' if details else None
        return self._list(_server.Server, base_path=base_path, **query)

    def update_server(
        self,
        server: str | _server.Server,
        **attrs: Any,
    ) -> _server.Server:
        """Update a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param attrs: The attributes to update on the server represented
            by ``server``.

        :returns: The updated server
        """
        return self._update(_server.Server, server, **attrs)

    def change_server_password(
        self, server: str | _server.Server, new_password: str
    ) -> None:
        """Change the administrator password

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param new_password: The new password to be set.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.change_password(self, new_password)

    def get_server_password(self, server: str | _server.Server) -> str | None:
        """Get the administrator password

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: encrypted password.
        """
        server = self._get_resource(_server.Server, server)
        return server.get_password(self)

    def clear_server_password(self, server: str | _server.Server) -> None:
        """Clear the administrator password

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.clear_password(self)

    def reset_server_state(
        self, server: str | _server.Server, state: str
    ) -> None:
        """Reset the state of server

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param state: The state of the server to be set, `active` or
            `error` are valid.

        :returns: None
        """
        res = self._get_base_resource(server, _server.Server)
        res.reset_state(self, state)

    def reboot_server(
        self, server: str | _server.Server, reboot_type: str
    ) -> None:
        """Reboot a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param reboot_type: The type of reboot to perform.
            "HARD" and "SOFT" are the current options.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.reboot(self, reboot_type)

    def rebuild_server(
        self,
        server: str | _server.Server,
        image: str | _image_v2.Image,
        **attrs: Any,
    ) -> _server.Server:
        """Rebuild a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param name: The name of the server
        :param admin_password: The administrator password
        :param preserve_ephemeral: Indicates whether the server
            is rebuilt with the preservation of the ephemeral partition.
            *Default: False*
        :param image: The id of an image to rebuild with. *Default: None*
        :param access_ipv4: The IPv4 address to rebuild with.
            *Default: None*
        :param access_ipv6: The IPv6 address to rebuild with.
            *Default: None*
        :param metadata: A dictionary of metadata to rebuild with.
            *Default: None*
        :param personality: A list of dictionaries, each including a
            **path** and **contents** key, to be injected
            into the rebuilt server at launch.
            *Default: None*
        :param disk_config: How the disk is partitioned on the rebuilt
            server. One of: ``AUTO``, ``MANUAL``. *Default: None*

        :returns: The rebuilt :class:`~openstack.compute.v2.server.Server`
            instance.
        """
        server = self._get_resource(_server.Server, server)
        return server.rebuild(self, image=image, **attrs)

    def resize_server(
        self,
        server: str | _server.Server,
        flavor: str | _flavor.Flavor,
        *,
        disk_config: str | UNSET | None = UNSET,
    ) -> None:
        """Resize a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param flavor: Either the ID of a flavor or a
            :class:`~openstack.compute.v2.flavor.Flavor` instance.
        :param disk_config: How the disk is partitioned on the resized
            server. One of: ``AUTO``, ``MANUAL``. (Optional)

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        flavor_id = resource.Resource._get_id(flavor)
        server.resize(self, flavor_id, disk_config=disk_config)

    def confirm_server_resize(self, server: str | _server.Server) -> None:
        """Confirm a server resize

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.confirm_resize(self)

    def revert_server_resize(self, server: str | _server.Server) -> None:
        """Revert a server resize

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.revert_resize(self)

    def create_server_image(
        self,
        server: str | _server.Server,
        name: str,
        metadata: dict[str, str] | None = None,
        wait: bool = False,
        timeout: float = 120,
    ) -> _image_v2.Image:
        """Create an image from a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param name: The name of the image to be created.
        :param metadata: A dictionary of metadata to be set on the image.

        :returns: :class:`~openstack.image.v2.image.Image` object.
        """
        server = self._get_resource(_server.Server, server)
        image_id = server.create_image(self, name, metadata)

        image = cast(
            _image_v2.Image,
            self._connection.get_image(image_id),
        )
        if not wait:
            return image

        return cast(
            _image_v2.Image,
            self._connection.wait_for_image(image, timeout=timeout),
        )

    def backup_server(
        self,
        server: str | _server.Server,
        name: str,
        backup_type: str,
        rotation: int,
        *,
        wait: bool = False,
        timeout: int = 120,
    ) -> _image_v2.Image:
        """Backup a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param name: The name of the backup image.
        :param backup_type: The type of the backup, for example, daily.
        :param rotation: The rotation of the back up image, the oldest
            image will be removed when image count exceed
            the rotation count.
        :param bool wait: If ``True``, waits for image to reach
            ``active`` status before returning.
        :param int timeout: The maximum number of seconds to wait for
            the image to become active when ``wait`` is ``True``.

        :returns: :class:`~openstack.image.v2.image.Image` object.
        """
        server = self._get_resource(_server.Server, server)
        image_id = server.backup(self, name, backup_type, rotation)

        image = cast(
            _image_v2.Image,
            self._connection.get_image(image_id),
        )
        if not wait:
            return image

        return cast(
            _image_v2.Image,
            self._connection.wait_for_image(image, timeout=timeout),
        )

    def pause_server(self, server: str | _server.Server) -> None:
        """Pauses a server and changes its status to ``PAUSED``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.pause(self)

    def unpause_server(self, server: str | _server.Server) -> None:
        """Unpauses a paused server and changes its status to ``ACTIVE``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.unpause(self)

    def suspend_server(self, server: str | _server.Server) -> None:
        """Suspends a server and changes its status to ``SUSPENDED``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.suspend(self)

    def resume_server(self, server: str | _server.Server) -> None:
        """Resumes a suspended server and changes its status to ``ACTIVE``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.resume(self)

    def lock_server(
        self,
        server: str | _server.Server,
        locked_reason: str | None = None,
    ) -> None:
        """Locks a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param locked_reason: The reason behind locking the server. Limited to
            255 characters in length.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.lock(self, locked_reason=locked_reason)

    def unlock_server(self, server: str | _server.Server) -> None:
        """Unlocks a locked server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.unlock(self)

    @renamed_param('image_ref', 'image')
    def rescue_server(
        self,
        server: str | _server.Server,
        admin_pass: str | None = None,
        image: str | _image_v2.Image | None = None,
    ) -> None:
        """Puts a server in rescue mode and changes it status to ``RESCUE``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param admin_pass: The password for the rescued server. If you omit
            this parameter, the operation generates a new
            password.
        :param image: The image reference to use to rescue your server.
            This can be the image ID or its full URL. If you
            omit this parameter, the base image reference will
            be used.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.rescue(self, admin_pass=admin_pass, image=image)

    def unrescue_server(self, server: str | _server.Server) -> None:
        """Unrescues a server and changes its status to ``ACTIVE``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.unrescue(self)

    def evacuate_server(
        self,
        server: str | _server.Server,
        host: str | None = None,
        admin_pass: str | None = None,
        force: bool | None = None,
        *,
        on_shared_storage: bool | None = None,
    ) -> None:
        """Evacuates a server from a failed host to a new host.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param host: An optional parameter specifying the name or ID of the
            host to which the server is evacuated.
        :param admin_pass: An optional parameter specifying the administrative
            password to access the evacuated or rebuilt server.
        :param force: Force an evacuation by not verifying the provided
            destination host by the scheduler. (New in API version
            2.29).
        :param on_shared_storage: Whether the host is using shared storage.
            (Optional) (Only supported before API version 2.14)
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.evacuate(
            self,
            host=host,
            admin_pass=admin_pass,
            force=force,
            on_shared_storage=on_shared_storage,
        )

    def start_server(self, server: str | _server.Server) -> None:
        """Starts a stopped server and changes its state to ``ACTIVE``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.start(self)

    def stop_server(self, server: str | _server.Server) -> None:
        """Stops a running server and changes its state to ``SHUTOFF``.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.stop(self)

    def restore_server(self, server: str | _server.Server) -> None:
        """Restore a soft-deleted server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.restore(self)

    def shelve_server(self, server: str | _server.Server) -> None:
        """Shelves a server.

        All associated data and resources are kept but anything still in
        memory is not retained. Policy defaults enable only users with
        administrative role or the owner of the server to perform this
        operation. Cloud provides could change this permission though.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.shelve(self)

    def shelve_offload_server(self, server: str | _server.Server) -> None:
        """Shelve-offloads, or removes, a server

        Data and resource associations are deleted.

        Policy defaults enable only users with administrative role or the owner
        of the server to perform this operation. Cloud provides could change
        this permission though.

        Note that in some clouds, shelved servers are automatically offloaded,
        sometimes after a certain time period.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.shelve_offload(self)

    def unshelve_server(
        self,
        server: str | _server.Server,
        *,
        host: str | None = None,
        availability_zone: str | UNSET | None = UNSET,
    ) -> None:
        """Unshelves or restores a shelved server.

        Policy defaults enable only users with administrative role or the
        owner of the server to perform this operation. Cloud provides could
        change this permission though.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param host: An optional parameter specifying the name the compute
            host to unshelve to. (New in API version 2.91).
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.unshelve(self, host=host, availability_zone=availability_zone)

    def trigger_server_crash_dump(self, server: str | _server.Server) -> None:
        """Trigger a crash dump in a server.

        When a server starts behaving oddly at a fundamental level, it maybe be
        useful to get a kernel level crash dump to debug further. The crash
        dump action forces a crash dump followed by a system reboot of the
        server. Once the server comes back online, you can find a Kernel Crash
        Dump file in a certain location of the filesystem. For example, for
        Ubuntu you can find it in the /var/crash directory.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.trigger_crash_dump(self)

    def add_tag_to_server(
        self, server: str | _server.Server, tag: str
    ) -> None:
        """Add a tag to a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param tag: The tag to add.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.add_tag(self, tag)

    def remove_tag_from_server(
        self, server: str | _server.Server, tag: str
    ) -> None:
        """Remove a tag from a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param tag: The tag to remove.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.remove_tag(self, tag)

    def remove_tags_from_server(self, server: str | _server.Server) -> None:
        """Remove all tags from a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param tag: The tag to remove.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.remove_all_tags(self)

    # ====== Server Security Groups ======

    def fetch_server_security_groups(
        self, server: str | _server.Server
    ) -> _server.Server:
        """Fetch security groups with details for a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.

        :returns: updated :class:`~openstack.compute.v2.server.Server` instance
        """
        server = self._get_resource(_server.Server, server)
        return server.fetch_security_groups(self)

    def add_security_group_to_server(
        self,
        server: str | _server.Server,
        security_group: str | _sg.SecurityGroup,
    ) -> None:
        """Add a security group to a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param security_group: Either the ID or name of a security group or a
            :class:`~openstack.network.v2.security_group.SecurityGroup`
            instance.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        sec_group = self._get_resource(_sg.SecurityGroup, security_group)
        server.add_security_group(self, sec_group.name or sec_group.id)

    def remove_security_group_from_server(
        self,
        server: str | _server.Server,
        security_group: str | _sg.SecurityGroup,
    ) -> None:
        """Remove a security group from a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param security_group: Either the ID or name of a security group or a
            :class:`~openstack.network.v2.security_group.SecurityGroup`
            instance.

        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        sec_group = self._get_resource(_sg.SecurityGroup, security_group)
        server.remove_security_group(self, sec_group.name or sec_group.id)

    # ====== Server IPs ======

    @renamed_param('network_id', 'network')
    def add_fixed_ip_to_server(
        self, server: str | _server.Server, network: str | _network.Network
    ) -> None:
        """Adds a fixed IP address to a server instance.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param network: The ID or a
            :class:`~openstack.network.v2.network.Network` instance of the
            network from which a fixed IP address is about to be allocated.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.add_fixed_ip(self, resource.Resource._get_id(network))

    def remove_fixed_ip_from_server(
        self, server: str | _server.Server, address: str
    ) -> None:
        """Removes a fixed IP address from a server instance.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param address: The fixed IP address to be disassociated from the
            server.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.remove_fixed_ip(self, address)

    def add_floating_ip_to_server(
        self,
        server: str | _server.Server,
        address: str,
        fixed_address: str | None = None,
    ) -> None:
        """Adds a floating IP address to a server instance.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param address: The floating IP address to be added to the server.
        :param fixed_address: The fixed IP address to be associated with the
            floating IP address. Used when the server is
            connected to multiple networks.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.add_floating_ip(self, address, fixed_address=fixed_address)

    def remove_floating_ip_from_server(
        self, server: str | _server.Server, address: str
    ) -> None:
        """Removes a floating IP address from a server instance.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param address: The floating IP address to be disassociated from the
            server.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.remove_floating_ip(self, address)

    # ====== Server Interfaces ======

    def create_server_interface(
        self,
        server: str | _server.Server,
        **attrs: Any,
    ) -> _server_interface.ServerInterface:
        """Create a new server interface from attributes

        :param server: The server can be either the ID of a server or a
                       :class:`~openstack.compute.v2.server.Server` instance
                       that the interface belongs to.
        :param attrs: Keyword arguments which will be used to create
            a :class:`~openstack.compute.v2.server_interface.ServerInterface`,
            comprised of the properties on the ServerInterface class.

        :returns: The results of server interface creation
        """
        server_id = resource.Resource._get_id(server)
        return self._create(
            _server_interface.ServerInterface,
            server_id=server_id,
            **attrs,
        )

    def delete_server_interface(
        self,
        server_interface: str | _server_interface.ServerInterface,
        server: str | _server.Server | None = None,
        ignore_missing: bool = True,
    ) -> None:
        """Delete a server interface

        :param server_interface:
            The value can be either the ID of a server interface or a
            :class:`~openstack.compute.v2.server_interface.ServerInterface`
            instance.
        :param server: This parameter need to be specified when ServerInterface
            ID is given as value. It can be either the ID of a
            server or a :class:`~openstack.compute.v2.server.Server`
            instance that the interface belongs to.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the server interface does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent server interface.

        :returns: ``None``
        """
        server_id = self._get_uri_attribute(
            server_interface,
            server,
            "server_id",
        )
        server_interface = resource.Resource._get_id(server_interface)

        self._delete(
            _server_interface.ServerInterface,
            server_interface,
            server_id=server_id,
            ignore_missing=ignore_missing,
        )

    def get_server_interface(
        self,
        server_interface: str | _server_interface.ServerInterface,
        server: str | _server.Server | None = None,
    ) -> _server_interface.ServerInterface:
        """Get a single server interface

        :param server_interface:
            The value can be the ID of a server interface or a
            :class:`~openstack.compute.v2.server_interface.ServerInterface`
            instance.
        :param server: This parameter need to be specified when ServerInterface
            ID is given as value. It can be either the ID of a
            server or a :class:`~openstack.compute.v2.server.Server`
            instance that the interface belongs to.

        :returns: One
            :class:`~openstack.compute.v2.server_interface.ServerInterface`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        server_id = self._get_uri_attribute(
            server_interface,
            server,
            "server_id",
        )
        server_interface = resource.Resource._get_id(server_interface)

        return self._get(
            _server_interface.ServerInterface,
            server_id=server_id,
            port_id=server_interface,
        )

    def server_interfaces(
        self,
        server: str | _server.Server,
        **query: Any,
    ) -> Generator[_server_interface.ServerInterface, None, None]:
        """Return a generator of server interfaces

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param query: Optional query parameters to be sent to limit the
            resources being returned.

        :returns: A generator of ServerInterface objects
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            _server_interface.ServerInterface,
            server_id=server_id,
            **query,
        )

    def server_ips(
        self,
        server: str | _server.Server,
        network_label: str | None = None,
    ) -> Generator[server_ip.ServerIP, None, None]:
        """Return a generator of server IPs

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param network_label: The name of a particular network to list
            IP addresses from.

        :returns: A generator of ServerIP objects
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            server_ip.ServerIP,
            server_id=server_id,
            network_label=network_label,
        )

    def availability_zones(
        self,
        details: bool = False,
    ) -> Generator[availability_zone.AvailabilityZone, None, None]:
        """Return a generator of availability zones

        :param details: Return extra details about the availability
            zones. This defaults to `False` as it generally
            requires extra permission.

        :returns: A generator of availability zone
            :class:`~openstack.compute.v2.availability_zone.AvailabilityZone`
        """
        base_path = '/os-availability-zone/detail' if details else None

        return self._list(
            availability_zone.AvailabilityZone,
            base_path=base_path,
        )

    # ====== Server Metadata ======

    def fetch_server_metadata(
        self, server: str | _server.Server
    ) -> _server.Server:
        """Return a dictionary of metadata for a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` or
            :class:`~openstack.compute.v2.server.ServerDetail`
            instance.

        :returns: A :class:`~openstack.compute.v2.server.Server` with the
            server's metadata. All keys and values are Unicode text.
        """
        res = self._get_base_resource(server, _server.Server)
        return res.fetch_metadata(self)

    # TODO(stephenfin): Remove in 5.0
    def get_server_metadata(
        self, server: str | _server.Server
    ) -> _server.Server:
        """Return a dictionary of metadata for a server

        .. deprecated:: 4.14.0
            Use :meth:`fetch_server_metadata` instead.
        """
        warnings.warn(
            "The 'get_server_metadata' method is deprecated; use "
            "'fetch_server_metadata' instead.",
            os_warnings.RemovedInSDK50Warning,
        )
        return self.fetch_server_metadata(server)

    def set_server_metadata(
        self, server: str | _server.Server, **metadata: Any
    ) -> _server.Server:
        """Update metadata for a server

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param metadata: Key/value pairs to be updated in the server's
            metadata. No other metadata is modified by this call.

        :returns: A :class:`~openstack.compute.v2.server.Server` with only the
            server's metadata.
        """
        res = self._get_base_resource(server, _server.Server)
        return res.set_metadata(self, metadata=metadata)

    def delete_server_metadata(
        self,
        server: str | _server.Server,
        keys: Iterable[str] | None = None,
    ) -> None:
        """Delete metadata for a server

        Note: This method will do a HTTP DELETE request for every key in keys.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param keys: The keys to delete. If omitted, all metadata is removed.

        :returns: ``None``
        """
        res = self._get_base_resource(server, _server.Server)
        if keys is not None:
            # Use a set snapshot to avoid "changed during iteration" errors
            for key in set(keys):
                res.delete_metadata_item(self, key)
        else:
            res.delete_metadata(self)

    # ====== Server Groups ======

    def create_server_group(self, **attrs: Any) -> _server_group.ServerGroup:
        """Create a new server group from attributes

        :param attrs: Keyword arguments which will be used to create
            a :class:`~openstack.compute.v2.server_group.ServerGroup`,
            comprised of the properties on the ServerGroup class.

        :returns: The results of server group creation
        """
        return self._create(_server_group.ServerGroup, **attrs)

    def delete_server_group(
        self,
        server_group: str | _server_group.ServerGroup,
        ignore_missing: bool = True,
    ) -> None:
        """Delete a server group

        :param server_group: The value can be either the ID of a server group
            or a :class:`~openstack.compute.v2.server_group.ServerGroup`
            instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the server group does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent server group.

        :returns: ``None``
        """
        self._delete(
            _server_group.ServerGroup,
            server_group,
            ignore_missing=ignore_missing,
        )

    @overload
    def find_server_group(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        all_projects: bool = False,
    ) -> _server_group.ServerGroup: ...

    @overload
    def find_server_group(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        all_projects: bool = False,
    ) -> _server_group.ServerGroup | None: ...

    def find_server_group(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        all_projects: bool = False,
    ) -> _server_group.ServerGroup | None:
        """Find a single server group

        :param name_or_id: The name or ID of a server group.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist. When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.
        :param all_projects: When set to ``True``, search for server
            groups by name across all projects. Note that this will likely
            result in a higher chance of duplicates. Admin-only by default.

        :returns: One :class:`~openstack.compute.v2.server_group.ServerGroup`
            or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        query = {}
        if all_projects:
            query['all_projects'] = True
        return self._find(
            _server_group.ServerGroup,
            name_or_id,
            ignore_missing=ignore_missing,
            **query,
        )

    def get_server_group(
        self, server_group: str | _server_group.ServerGroup
    ) -> _server_group.ServerGroup:
        """Get a single server group

        :param server_group: The value can be the ID of a server group or a
            :class:`~openstack.compute.v2.server_group.ServerGroup`
            instance.

        :returns:
            A :class:`~openstack.compute.v2.server_group.ServerGroup` object.
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        return self._get(_server_group.ServerGroup, server_group)

    def server_groups(
        self,
        *,
        all_projects: bool = False,
        **query: Any,
    ) -> Generator[_server_group.ServerGroup, None, None]:
        """Return a generator of server groups

        :param all_projects: When set to ``True``, lists servers groups
            from all projects. Admin-only by default.
        :param query: Optional query parameters to be sent to limit
            the resources being returned.

        :returns: A generator of ServerGroup objects
        """
        if all_projects:
            query['all_projects'] = True
        return self._list(_server_group.ServerGroup, **query)

    # ====== Hypervisors ======

    def hypervisors(
        self,
        details: bool = False,
        **query: Any,
    ) -> Generator[_hypervisor.Hypervisor, None, None]:
        """Return a generator of hypervisors

        :param details: When set to the default, ``False``,
            :class:`~openstack.compute.v2.hypervisor.Hypervisor`
            instances will be returned with only basic information populated.
        :param query: Optional query parameters to be sent to limit
            the resources being returned.

        :returns: A generator of hypervisor
        """
        base_path = '/os-hypervisors/detail' if details else None
        if (
            'hypervisor_hostname_pattern' in query
            and not utils.supports_microversion(self, '2.53')
        ):
            # Until 2.53 we need to use other API
            base_path = '/os-hypervisors/{pattern}/search'.format(
                pattern=query.pop('hypervisor_hostname_pattern')
            )
        return self._list(_hypervisor.Hypervisor, base_path=base_path, **query)

    @overload
    def find_hypervisor(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        *,
        details: bool = True,
    ) -> _hypervisor.Hypervisor: ...

    @overload
    def find_hypervisor(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _hypervisor.Hypervisor | None: ...

    def find_hypervisor(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        *,
        details: bool = True,
    ) -> _hypervisor.Hypervisor | None:
        """Find a single hypervisor

        :param name_or_id: The name or ID of a hypervisor
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the resource does not exist. When set to ``True``, None will
            be returned when attempting to find a nonexistent resource.
        :param details: When set to ``False``
            instances with only basic data will be returned. The default,
            ``True``, will cause instances with full data to be returned.

        :returns: One: class:`~openstack.compute.v2.hypervisor.Hypervisor`
            or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        list_base_path = '/os-hypervisors/detail' if details else None
        return self._find(
            _hypervisor.Hypervisor,
            name_or_id,
            list_base_path=list_base_path,
            ignore_missing=ignore_missing,
        )

    def get_hypervisor(
        self, hypervisor: str | _hypervisor.Hypervisor
    ) -> _hypervisor.Hypervisor:
        """Get a single hypervisor

        :param hypervisor: The value can be the ID of a hypervisor or a
            :class:`~openstack.compute.v2.hypervisor.Hypervisor`
            instance.

        :returns:
            A :class:`~openstack.compute.v2.hypervisor.Hypervisor` object.
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        return self._get(_hypervisor.Hypervisor, hypervisor)

    def get_hypervisor_uptime(
        self, hypervisor: str | _hypervisor.Hypervisor
    ) -> _hypervisor.Hypervisor:
        """Get uptime information for hypervisor

        :param hypervisor: The value can be the ID of a hypervisor or a
            :class:`~openstack.compute.v2.hypervisor.Hypervisor`
            instance.

        :returns:
            A :class:`~openstack.compute.v2.hypervisor.Hypervisor` object.
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        hypervisor = self._get_resource(_hypervisor.Hypervisor, hypervisor)
        return hypervisor.get_uptime(self)

    # ====== Services ======

    def _get_service(
        self,
        service: str | _service.Service | None,
        *,
        binary: str | None = None,
        host: str | None = None,
    ) -> _service.Service:
        if service is not None:
            # if we're on 2.53+, we can rely on service IDs, otherwise we
            # require a binary and host
            if utils.supports_microversion(self, '2.53'):
                if isinstance(service, str):
                    return self._get_resource(_service.Service, service)
                if service.id is not None:
                    return service
            else:
                if (
                    isinstance(service, _service.Service)
                    and service.host
                    and service.binary
                ):
                    return service

        if binary is None or host is None:
            raise ValueError(
                'Either service instance should have host and binary '
                'or they should be passed'
            )

        if utils.supports_microversion(self, '2.53'):
            services = list(self.services(host=host, binary=binary))
            if not services:
                raise exceptions.SDKException('Found no matches for service')
            if len(services) > 1:
                raise exceptions.SDKException(
                    'Found multiple matches for services: {services}'
                )
            return services[0]
        else:
            return self._get_resource(_service.Service, service)

    def update_service_forced_down(
        self,
        service: str | _service.Service | None,
        host: str | None = None,
        binary: str | None = None,
        forced: bool = True,
    ) -> _service.Service | None:
        """Update service forced_down information

        :param service: Either the ID of a service or a
            :class:`~openstack.compute.v2.service.Service` instance.
        :param host: The host where service runs.
        :param binary: The name of service.
        :param forced: Whether or not this service was forced down
            manually by an administrator after the service was fenced.

        :returns: Updated service instance
        """
        service = self._get_service(service, host=host, binary=binary)
        if utils.supports_microversion(self, '2.53'):
            return self.update_service(service, forced_down=forced)

        service.set_forced_down(self, host, binary, forced)
        return None

    force_service_down = update_service_forced_down

    def disable_service(
        self,
        service: str | _service.Service | None,
        host: str | None = None,
        binary: str | None = None,
        disabled_reason: str | None = None,
    ) -> _service.Service | None:
        """Disable a service

        :param service: Either the ID of a service or a
            :class:`~openstack.compute.v2.service.Service` instance.
        :param host: The host where service runs.
        :param binary: The name of service.
        :param disabled_reason: The reason of force down a service.

        :returns: Updated service instance
        """
        service = self._get_service(service, host=host, binary=binary)
        if utils.supports_microversion(self, '2.53'):
            attrs = {'status': 'disabled'}
            if disabled_reason:
                attrs['disabled_reason'] = disabled_reason
            return self.update_service(service, **attrs)

        return service.disable(self, host, binary, disabled_reason)

    def enable_service(
        self,
        service: str | _service.Service | None,
        host: str | None = None,
        binary: str | None = None,
    ) -> _service.Service | None:
        """Enable a service

        :param service: Either the ID of a service, a
            :class:`~openstack.compute.v2.service.Service` instance, or None.
        :param host: The host where service runs.
        :param binary: The name of service.

        :returns: Updated service instance
        """
        service = self._get_service(service, host=host, binary=binary)
        if utils.supports_microversion(self, '2.53'):
            return self.update_service(service, status='enabled')

        return service.enable(self, host, binary)

    def services(
        self, **query: Any
    ) -> Generator[_service.Service, None, None]:
        """Return a generator of service

        :param query: Query parameters
        :returns: A generator of service
        """
        return self._list(_service.Service, **query)

    @overload
    def find_service(
        self,
        name_or_id: str,
        ignore_missing: Literal[False],
        **query: Any,
    ) -> _service.Service: ...

    @overload
    def find_service(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        **query: Any,
    ) -> _service.Service | None: ...

    def find_service(
        self,
        name_or_id: str,
        ignore_missing: bool = True,
        **query: Any,
    ) -> _service.Service | None:
        """Find a service from name or id to get the corresponding info

        :param name_or_id: The name or id of a service
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the resource does not exist.
            When set to ``True``, None will be returned when
            attempting to find a nonexistent resource.
        :param query: Additional attributes like 'host'

        :returns: One: class:`~openstack.compute.v2.service.Service` or None
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        :raises: :class:`~openstack.exceptions.DuplicateResource` when multiple
            resources are found.
        """
        return self._find(
            _service.Service,
            name_or_id,
            ignore_missing=ignore_missing,
            **query,
        )

    def delete_service(
        self, service: str | _service.Service, ignore_missing: bool = True
    ) -> None:
        """Delete a service

        :param service: The value can be either the ID of a service or a
            :class:`~openstack.compute.v2.service.Service` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the service does not exist.  When set to ``True``, no
            exception will be set when attempting to delete a nonexistent
            service.

        :returns: ``None``
        """
        self._delete(_service.Service, service, ignore_missing=ignore_missing)

    def update_service(
        self,
        service: str | _service.Service,
        **attrs: Any,
    ) -> _service.Service:
        """Update a service

        :param service: Either the ID of a service or a
            :class:`~openstack.compute.v2.service.Service` instance.
        :param attrs: The attributes to update on the service represented
            by ``service``.

        :returns: The updated service
        """
        if not utils.supports_microversion(self, '2.53'):
            raise exceptions.SDKException(
                'Method require at least microversion 2.53'
            )

        return self._update(_service.Service, service, **attrs)

    # ====== Volume Attachments ======

    # TODO(stephenfin): Make the volume argument required in 5.0
    def create_volume_attachment(
        self,
        server: str | _server.Server,
        volume: str | _volume.Volume | None = None,
        **attrs: Any,
    ) -> _volume_attachment.VolumeAttachment:
        """Create a new volume attachment from attributes

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            volume is attached to.
        :param volume: The value can be either the ID of a volume or a
            :class:`~openstack.block_storage.v3.volume.Volume` instance.
        :param attrs: Keyword arguments which will be used to create a
            :class:`~openstack.compute.v2.volume_attachment.VolumeAttachment`,
            comprised of the properties on the VolumeAttachment class.

        :returns: The results of volume attachment creation
        """
        # if the user didn't pass the new 'volume' argument, they're probably
        # calling things using a legacy parameter
        if volume is None:
            # there are two ways to pass this legacy parameter: either using
            # the openstacksdk alias, 'volume_id', or using the real nova field
            # name, 'volumeId'
            if 'volume_id' in attrs:
                volume_id = attrs.pop('volume_id')
            elif 'volumeId' in attrs:
                volume_id = attrs.pop('volumeId')
            else:
                # the user has used neither the new way nor the old way so they
                # should start using the new way
                # NOTE(stephenfin): we intentionally mimic the behavior of a
                # missing positional parameter in stdlib
                # https://github.com/python/cpython/blob/v3.10.0/Lib/inspect.py#L1464-L1467
                raise TypeError(
                    'create_volume_attachment() missing 1 required positional '
                    'argument: volume'
                )

            # encourage users to the new way so we can eventually remove this
            # mess of logic
            deprecation_msg = (
                'This method was called with a volume_id or volumeId '
                'argument. This is legacy behavior that will be removed in '
                'a future version. Update callers to use a volume argument.'
            )
            warnings.warn(
                deprecation_msg,
                os_warnings.RemovedInSDK50Warning,
            )
        else:
            volume_id = resource.Resource._get_id(volume)

        server_id = resource.Resource._get_id(server)
        return self._create(
            _volume_attachment.VolumeAttachment,
            server_id=server_id,
            volume_id=volume_id,
            **attrs,
        )

    def update_volume_attachment(
        self,
        server: str | _server.Server,
        volume: str | _volume.Volume,
        volume_id: str | None = None,
        **attrs: Any,
    ) -> _volume_attachment.VolumeAttachment:
        """Update a volume attachment

        Note that the underlying API expects a volume ID, not a volume
        attachment ID. There is currently no way to update volume attachments
        by their own ID.

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            volume is attached to.
        :param volume: The value can be either the ID of a volume or a
            :class:`~openstack.block_storage.v3.volume.Volume` instance.
        :param volume_id: The ID of a volume to swap to. If this is not
            specified, we will default to not swapping the volume.
        :param attrs: The attributes to update on the volume attachment
            represented by ``volume_attachment``.

        :returns: ``None``
        """
        new_volume_id = volume_id

        server_id = resource.Resource._get_id(server)
        volume_id = resource.Resource._get_id(volume)

        if new_volume_id is None:
            new_volume_id = volume_id

        return self._update(
            _volume_attachment.VolumeAttachment,
            None,
            id=volume_id,
            server_id=server_id,
            volume_id=new_volume_id,
            **attrs,
        )

    # TODO(stephenfin): Remove this hack in openstacksdk 5.0
    def _verify_server_volume_args(
        self,
        server: str | _server.Server,
        volume: str | _volume.Volume,
    ) -> tuple[str | _server.Server, str | _volume.Volume]:
        deprecation_msg = (
            'The server and volume arguments to this function appear to '
            'be backwards and have been reversed. This is a breaking '
            'change introduced in openstacksdk 1.0. This shim will be '
            'removed in a future version'
        )

        # if we have even partial type information and things look as they
        # should, we can assume the user did the right thing
        if isinstance(server, _server.Server) or isinstance(
            volume, _volume.Volume
        ):
            return server, volume

        # conversely, if there's type info and things appear off, tell the user
        if isinstance(server, _volume.Volume) or isinstance(
            volume, _server.Server
        ):
            warnings.warn(
                deprecation_msg,
                os_warnings.RemovedInSDK50Warning,
            )
            return volume, server

        # without type info we have to try a find the server corresponding to
        # the provided ID and validate it
        if self.find_server(server, ignore_missing=True) is not None:
            return server, volume
        else:
            warnings.warn(
                deprecation_msg,
                os_warnings.RemovedInSDK50Warning,
            )
            return volume, server

    def delete_volume_attachment(
        self,
        server: str | _server.Server,
        volume: str | _volume.Volume,
        ignore_missing: bool = True,
    ) -> None:
        """Delete a volume attachment

        Note that the underlying API expects a volume ID, not a volume
        attachment ID. There is currently no way to delete volume attachments
        by their own ID.

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            volume is attached to.
        :param volume: The value can be the ID of a volume or a
            :class:`~openstack.block_storage.v3.volume.Volume` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the volume attachment does not exist. When set to ``True``, no
            exception will be set when attempting to delete a nonexistent
            volume attachment.

        :returns: ``None``
        """
        server, volume = self._verify_server_volume_args(server, volume)

        server_id = resource.Resource._get_id(server)
        volume_id = resource.Resource._get_id(volume)

        self._delete(
            _volume_attachment.VolumeAttachment,
            None,
            id=volume_id,
            server_id=server_id,
            ignore_missing=ignore_missing,
        )

    def get_volume_attachment(
        self,
        server: str | _server.Server,
        volume: str | _volume.Volume,
    ) -> _volume_attachment.VolumeAttachment:
        """Get a single volume attachment

        Note that the underlying API expects a volume ID, not a volume
        attachment ID. There is currently no way to retrieve volume attachments
        by their own ID.

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            volume is attached to.
        :param volume: The value can be the ID of a volume or a
            :class:`~openstack.block_storage.v3.volume.Volume` instance.

        :returns: One
            :class:`~openstack.compute.v2.volume_attachment.VolumeAttachment`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        server_id = resource.Resource._get_id(server)
        volume_id = resource.Resource._get_id(volume)

        return self._get(
            _volume_attachment.VolumeAttachment,
            id=volume_id,
            server_id=server_id,
        )

    def volume_attachments(
        self,
        server: str | _server.Server,
        **query: Any,
    ) -> Generator[_volume_attachment.VolumeAttachment, None, None]:
        """Return a generator of volume attachments

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param query: Query parameters

        :returns: A generator of VolumeAttachment objects
            :class:`~openstack.compute.v2.volume_attachment.VolumeAttachment`
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            _volume_attachment.VolumeAttachment,
            server_id=server_id,
            **query,
        )

    # ====== Server Migrations ======

    def migrate_server(
        self, server: str | _server.Server, *, host: str | None = None
    ) -> None:
        """Migrate a server from one host to another

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param host: The host to which to migrate the server.
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.migrate(self, host=host)

    def live_migrate_server(
        self,
        server: str | _server.Server,
        host: str | None = None,
        force: bool = False,
        block_migration: bool | str | None = None,
        disk_over_commit: bool | None = None,
    ) -> None:
        """Live migrate a server from one host to target host

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param host: The host to which to migrate the server. If the Nova
            service is too old, the host parameter implies force=True which
            causes the Nova scheduler to be bypassed. On such clouds, a
            ``ValueError`` will be thrown if ``host`` is given without
            ``force``.
        :param force: Force a live-migration by not verifying the provided
            destination host by the scheduler. This is unsafe and not
            recommended.
        :param block_migration: Perform a block live migration to the
            destination host by the scheduler.  Can be 'auto', True or False.
            Some clouds are too old to support 'auto', in which case a
            ValueError will be thrown. If omitted, the value will be 'auto' on
            clouds that support it, and False on clouds that do not.
        :param disk_over_commit: Whether to allow disk over-commit on the
            destination host. (Optional)
        :returns: None
        """
        server = self._get_resource(_server.Server, server)
        server.live_migrate(
            self,
            host=host,
            force=force,
            block_migration=block_migration,
            disk_over_commit=disk_over_commit,
        )

    def abort_server_migration(
        self,
        server_migration: str | _server_migration.ServerMigration,
        server: str | _server.Server,
        ignore_missing: bool = True,
    ) -> None:
        """Abort an in-progress server migration

        :param server_migration: The value can be either the ID of a server
            migration or a
            :class:`~openstack.compute.v2.server_migration.ServerMigration`
            instance.
        :param server: This parameter needs to be specified when
            ServerMigration ID is given as value. It can be either the ID of a
            server or a :class:`~openstack.compute.v2.server.Server` instance
            that the migration belongs to.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the server migration does not exist. When set to ``True``, no
            exception will be set when attempting to delete a nonexistent
            server migration.

        :returns: ``None``
        """
        server_id = self._get_uri_attribute(
            server_migration,
            server,
            'server_id',
        )
        server_migration = resource.Resource._get_id(server_migration)

        self._delete(
            _server_migration.ServerMigration,
            server_migration,
            server_id=server_id,
            ignore_missing=ignore_missing,
        )

    def force_complete_server_migration(
        self,
        server_migration: str | _server_migration.ServerMigration,
        server: str | _server.Server | None = None,
    ) -> None:
        """Force complete an in-progress server migration

        :param server_migration: The value can be either the ID of a server
            migration or a
            :class:`~openstack.compute.v2.server_migration.ServerMigration`
            instance.
        :param server: This parameter needs to be specified when
            ServerMigration ID is given as value. It can be either the ID of a
            server or a :class:`~openstack.compute.v2.server.Server` instance
            that the migration belongs to.

        :returns: ``None``
        """
        server_id = self._get_uri_attribute(
            server_migration,
            server,
            'server_id',
        )
        server_migration = self._get_resource(
            _server_migration.ServerMigration,
            server_migration,
            server_id=server_id,
        )
        server_migration.force_complete(self)

    def get_server_migration(
        self,
        server_migration: str | _server_migration.ServerMigration,
        server: str | _server.Server,
        ignore_missing: bool = True,
    ) -> _server_migration.ServerMigration:
        """Get a single server migration

        :param server_migration: The value can be the ID of a server migration
            or a
            :class:`~openstack.compute.v2.server_migration.ServerMigration`
            instance.
        :param server: This parameter need to be specified when ServerMigration
            ID is given as value. It can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            migration belongs to.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the server migration does not exist. When set to ``True``, no
            exception will be set when attempting to delete a nonexistent
            server migration.

        :returns: One
            :class:`~openstack.compute.v2.server_migration.ServerMigration`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        server_id = self._get_uri_attribute(
            server_migration,
            server,
            'server_id',
        )
        server_migration = resource.Resource._get_id(server_migration)

        return self._get(
            _server_migration.ServerMigration,
            server_migration,
            server_id=server_id,
            ignore_missing=ignore_missing,
        )

    def server_migrations(
        self,
        server: str | _server.Server,
    ) -> Generator[_server_migration.ServerMigration, None, None]:
        """Return a generator of migrations for a server.

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.

        :returns: A generator of ServerMigration objects
            :class:`~openstack.compute.v2.server_migration.ServerMigration`
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            _server_migration.ServerMigration,
            server_id=server_id,
        )

    # ====== Migrations ======

    def migrations(
        self,
        **query: Any,
    ) -> Generator[_migration.Migration, None, None]:
        """Return a generator of migrations for all servers.

        :param query: Optional query parameters to be sent to limit
            the migrations being returned.
        :returns: A generator of Migration objects
        """
        return self._list(_migration.Migration, **query)

    # ====== Server Diagnostics ======

    def get_server_diagnostics(
        self, server: str | _server.Server
    ) -> _server_diagnostics.ServerDiagnostics:
        """Get a single server diagnostics

        :param server: This parameter need to be specified when ServerInterface
            ID is given as value. It can be either the ID of a
            server or a :class:`~openstack.compute.v2.server.Server`
            instance that the interface belongs to.

        :returns: One
            :class:`~openstack.compute.v2.server_diagnostics.ServerDiagnostics`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        server_id = self._get_resource(_server.Server, server).id
        return self._get(
            _server_diagnostics.ServerDiagnostics,
            server_id=server_id,
            requires_id=False,
        )

    # ====== Project Usages ======

    def usages(
        self,
        start: datetime.datetime | None = None,
        end: datetime.datetime | None = None,
        **query: Any,
    ) -> Generator[_usage.Usage, None, None]:
        """Get project usages.

        :param start: Usage range start date.
        :param end: Usage range end date.
        :param query: Additional query parameters to use.
        :returns: A list of compute ``Usage`` objects.
        """
        if start is not None:
            query['start'] = start.isoformat()

        if end is not None:
            query['end'] = end.isoformat()

        return self._list(_usage.Usage, **query)

    def get_usage(
        self,
        project: str | _project.Project,
        start: datetime.datetime | None = None,
        end: datetime.datetime | None = None,
        **query: Any,
    ) -> _usage.Usage:
        """Get usage for a single project.

        :param project: ID or instance of
            :class:`~openstack.identity.v3.project.Project` of the project for
            which the usage should be retrieved.
        :param start: Usage range start date.
        :param end: Usage range end date.
        :param query: Additional query parameters to use.
        :returns: A compute ``Usage`` object.
        """
        project = self._get_resource(_project.Project, project)

        if start is not None:
            query['start'] = start.isoformat()

        if end is not None:
            query['end'] = end.isoformat()

        res = self._get_resource(_usage.Usage, project.id)
        return res.fetch(self, **query)

    # ====== Server Consoles ======

    def create_server_remote_console(
        self,
        server: str | _server.Server,
        **attrs: Any,
    ) -> _src.ServerRemoteConsole:
        """Create a remote console on the server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :returns: One
            :class:`~openstack.compute.v2.server_remote_console.ServerRemoteConsole`
        """
        server_id = resource.Resource._get_id(server)
        return self._create(
            _src.ServerRemoteConsole,
            server_id=server_id,
            **attrs,
        )

    def get_server_console_url(
        self, server: str | _server.Server, console_type: str
    ) -> dict[str, Any] | None:
        """Create a remote console on the server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param console_type: Type of the console connection.
        :returns: Dictionary with console type and url
        """
        server = self._get_resource(_server.Server, server)
        return server.get_console_url(self, console_type)

    def validate_console_auth_token(
        self, console_token: str
    ) -> _console_auth_token.ConsoleAuthToken:
        """Lookup console connection information for a console auth token.

        :param console_token: The console auth token as returned in the URL
            from get_server_console_url.
        :returns: Dictionary with connection details, varying by console type.
        """
        return self._get(_console_auth_token.ConsoleAuthToken, console_token)

    def get_server_console_output(
        self,
        server: str | _server.Server,
        length: int | None = None,
    ) -> dict[str, Any]:
        """Return the console output for a server.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param length: Optional number of line to fetch from the end of console
            log. All lines will be returned if this is not specified.
        :returns: The console output as a dict. Control characters will be
            escaped to create a valid JSON string.
        """
        server = self._get_resource(_server.Server, server)
        return server.get_console_output(self, length=length)

    def create_console(
        self,
        server: str | _server.Server,
        console_type: str,
        console_protocol: str | None = None,
    ) -> dict[str, Any] | None:
        """Create a remote console on the server.

        When microversion supported is higher then 2.6 remote console is
        created, otherwise deprecated call to get server console is issued.

        :param server: Either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance.
        :param console_type: Type of the remote console. Supported values as:
            * novnc
            * spice-html5
            * rdp-html5
            * serial
            * webmks (supported after 2.8)
            * spice-direct (supported after 2.99)
        :param console_protocol: Optional console protocol (is respected only
            after microversion 2.6).

        :returns: Dictionary with console type, connection details (a url), and
            optionally protocol.
        """
        server = self._get_resource(_server.Server, server)
        # NOTE: novaclient supports undocumented type xcpvnc also supported
        # historically by OSC. We support it, but do not document either.
        if utils.supports_microversion(self, '2.6'):
            console = self._create(
                _src.ServerRemoteConsole,
                server_id=server.id,
                type=console_type,
                protocol=console_protocol,
            )
            return console.to_dict()
        else:
            return server.get_console_url(self, console_type)

    # ====== Quota Class Sets ======

    def get_quota_class_set(
        self,
        quota_class_set: str | _quota_class_set.QuotaClassSet = 'default',
    ) -> _quota_class_set.QuotaClassSet:
        """Get a single quota class set

        Only one quota class is permitted, ``default``.

        :param quota_class_set: The value can be the ID of a quota class set
            (only ``default`` is supported) or a
            :class:`~openstack.compute.v2.quota_class_set.QuotaClassSet`
            instance.

        :returns: One
            :class:`~openstack.compute.v2.quota_class_set.QuotaClassSet`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        return self._get(_quota_class_set.QuotaClassSet, quota_class_set)

    def update_quota_class_set(
        self,
        quota_class_set: str | _quota_class_set.QuotaClassSet,
        **attrs: Any,
    ) -> _quota_class_set.QuotaClassSet:
        """Update a QuotaClassSet.

        Only one quota class is permitted, ``default``.

        :param quota_class_set: Either the ID of a quota class set (only
            ``default`` is supported) or a
            :class:`~openstack.compute.v2.quota_class_set.QuotaClassSet`
            instance.
        :param attrs: The attributes to update on the QuotaClassSet represented
            by ``quota_class_set``.

        :returns: The updated QuotaSet
        """
        return self._update(
            _quota_class_set.QuotaClassSet, quota_class_set, **attrs
        )

    # ====== Quota Sets ======

    def get_quota_set(
        self,
        project: str | _project.Project,
        usage: bool = False,
        **query: Any,
    ) -> _quota_set.QuotaSet:
        """Show QuotaSet information for the project.

        :param project: ID or instance of
            :class:`~openstack.identity.v3.project.Project` of the project for
            which the quota should be retrieved
        :param usage: When set to ``True`` quota usage and reservations
            would be filled.
        :param query: Additional query parameters to use.

        :returns: One :class:`~openstack.compute.v2.quota_set.QuotaSet`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        project = self._get_resource(_project.Project, project)
        res = self._get_resource(
            _quota_set.QuotaSet,
            None,
            project_id=project.id,
        )
        base_path = '/os-quota-sets/%(project_id)s/detail' if usage else None
        return res.fetch(self, base_path=base_path, **query)

    def get_quota_set_defaults(
        self, project: str | _project.Project
    ) -> _quota_set.QuotaSet:
        """Show QuotaSet defaults for the project.

        :param project: ID or instance of
            :class:`~openstack.identity.v3.project.Project` of the project for
            which the quota should be retrieved

        :returns: One :class:`~openstack.compute.v2.quota_set.QuotaSet`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        project = self._get_resource(_project.Project, project)
        res = self._get_resource(
            _quota_set.QuotaSet,
            None,
            project_id=project.id,
        )
        return res.fetch(
            self, base_path='/os-quota-sets/%(project_id)s/defaults'
        )

    def revert_quota_set(
        self,
        project: str | _project.Project,
        **query: Any,
    ) -> None:
        """Reset Quota for the project/user.

        :param project: ID or instance of
            :class:`~openstack.identity.v3.project.Project` of the project for
            which the quota should be reset.
        :param query: Additional parameters to be used.

        :returns: ``None``
        """
        project = self._get_resource(_project.Project, project)
        self._delete(
            _quota_set.QuotaSet,
            None,
            ignore_missing=False,
            project_id=project.id,
            params=query or None,
        )

    def update_quota_set(
        self,
        project: str | _project.Project | _quota_set.QuotaSet,
        *,
        user: str | _user.User | None = None,
        **attrs: Any,
    ) -> _quota_set.QuotaSet:
        """Update a QuotaSet.

        :param project: ID or instance of
            :class:`~openstack.identity.v3.project.Project` of the project for
            which the quota should be updated.
        :param user_id: Optional ID of the user to set quotas as.
        :param attrs: The attributes to update on the QuotaSet represented
            by ``quota_set``.

        :returns: The updated QuotaSet
        """
        if 'project_id' in attrs or isinstance(project, _quota_set.QuotaSet):
            warnings.warn(
                "The signature of 'update_quota_set' has changed and it "
                "now expects a Project as the first argument, in line "
                "with the other quota set methods.",
                os_warnings.RemovedInSDK50Warning,
            )
            if user is not None:
                raise exceptions.SDKException(
                    'The user argument can only be provided once the entire '
                    'call has been updated.'
                )

            if 'query' in attrs:
                warnings.warn(
                    "The query argument is no longer supported and should "
                    "be removed.",
                    os_warnings.RemovedInSDK50Warning,
                )
                query = attrs.pop('query') or {}
            else:
                query = {}

            res = self._get_resource(
                _quota_set.QuotaSet,
                cast('str | _quota_set.QuotaSet | None', project),
                **attrs,
            )
            return res.commit(self, **query)
        else:
            project = self._get_resource(_project.Project, project)
            attrs['project_id'] = project.id

            if user:
                user = self._get_resource(_user.User, user)
                query = {'user_id': user.id}
            else:
                query = {}

            # we don't use Proxy._update since that doesn't allow passing
            # arbitrary query string parameters
            quota_set = self._get_resource(_quota_set.QuotaSet, None, **attrs)
            return quota_set.commit(self, **query)

    # ====== Server Actions ======

    def get_server_action(
        self,
        server_action: str | _server_action.ServerAction,
        server: str | _server.Server,
        ignore_missing: bool = True,
    ) -> _server_action.ServerAction:
        """Get a single server action

        :param server_action: The value can be the ID of a server action or a
            :class:`~openstack.compute.v2.server_action.ServerAction` instance.
        :param server: This parameter need to be specified when ServerAction ID
            is given as value. It can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            action is associated with.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be raised
            when the server action does not exist. When set to ``True``, no
            exception will be set when attempting to retrieve a non-existent
            server action.

        :returns: One :class:`~openstack.compute.v2.server_action.ServerAction`
        :raises: :class:`~openstack.exceptions.NotFoundException` when no
            resource can be found.
        """
        server_id = self._get_uri_attribute(server_action, server, 'server_id')
        server_action = resource.Resource._get_id(server_action)

        return self._get(
            _server_action.ServerAction,
            server_id=server_id,
            request_id=server_action,
            ignore_missing=ignore_missing,
        )

    def server_actions(
        self,
        server: str | _server.Server,
        **query: Any,
    ) -> Generator[_server_action.ServerAction, None, None]:
        """Return a generator of server actions

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param query: Optional query parameters to be sent to limit
            the actions being returned.

        :returns: A generator of ServerAction objects
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            _server_action.ServerAction,
            server_id=server_id,
            **query,
        )

    # ====== Utilities ======

    def wait_for_server(
        self,
        server: _server.Server,
        status: str = 'ACTIVE',
        failures: list[str] | None = None,
        interval: float | None = 2,
        wait: float | None = 120,
        callback: Callable[[int], None] | None = None,
    ) -> _server.Server:
        """Wait for a server to be in a particular status.

        :param server: The :class:`~openstack.compute.v2.server.Server` to wait
            on to reach the specified status.
        :type server: :class:`~openstack.compute.v2.server.Server`:
        :param status: Desired status.
        :type status: str
        :param failures: Statuses that would be interpreted as failures.
        :type failures: :py:class:`list`
        :param interval: Number of seconds to wait before to consecutive
            checks. Default to 2.
        :type interval: int
        :param wait: Maximum number of seconds to wait before the change.
            Default to 120.
        :param callback: A callback function. This will be called with a single
            value, progress, which is a percentage value from 0-100.
        :type callback: callable

        :returns: The resource is returned on success.
        :raises: :class:`~openstack.exceptions.ResourceTimeout` if transition
            to the desired status failed to occur in specified seconds.
        :raises: :class:`~openstack.exceptions.ResourceFailure` if the resource
            has transited to one of the failure statuses.
        :raises: :class:`~AttributeError` if the resource does not have a
            ``status`` attribute.
        """
        failures = ['ERROR'] if failures is None else failures
        return resource.wait_for_status(
            self,
            server,
            status,
            failures,
            interval,
            wait,
            callback=callback,
        )

    def wait_for_status(
        self,
        res: resource.ResourceT,
        status: str,
        failures: list[str] | None = None,
        interval: float | None = 2,
        wait: float | None = None,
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
        wait: float | None = 120,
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

    def _get_cleanup_dependencies(self) -> dict[str, Any]:
        return {
            'compute': {
                'before': ['block_storage', 'network', 'identity', 'image']
            }
        }

    def _service_cleanup(
        self,
        dry_run: bool = True,
        client_status_queue: queue.Queue[resource.Resource] | None = None,
        identified_resources: dict[str, resource.Resource] | None = None,
        filters: dict[str, Any] | None = None,
        resource_evaluation_fn: Callable[
            [
                resource.Resource,
                dict[str, Any] | None,
                dict[str, resource.Resource] | None,
            ],
            bool,
        ]
        | None = None,
        skip_resources: Sequence[str] | None = None,
    ) -> None:
        if self.should_skip_resource_cleanup("server", skip_resources):
            return

        if identified_resources is None:
            identified_resources = {}

        def cleanup_server_trunks(server: _server.Server) -> bool:
            # Nova may delete the server's ports, so eligible trunks must
            # go first. Pre-existing ports can outlive the server.
            return all(
                self._connection.network._service_cleanup_trunk(
                    port,
                    dry_run=dry_run,
                    client_status_queue=client_status_queue,
                    identified_resources=identified_resources,
                    filters=filters,
                    resource_evaluation_fn=resource_evaluation_fn,
                    skip_resources=skip_resources,
                )
                for port in self._connection.network.ports(device_id=server.id)
                if port.trunk_details
            )

        servers = []

        def delete_server_and_trunks(server: _server.Server) -> None:
            # Nova cannot delete a trunk parent port, so deleting the server
            # would fail and leave it in ERROR. Keep it if a trunk remains.
            if not cleanup_server_trunks(server):
                raise exceptions.SDKException(
                    f'Trunks on ports of server {server.id} were not removed'
                )
            self.delete_server(server)
            servers.append(server)
            # To properly identify consequences we need to tell others that
            # the ports will disappear as well
            for port in self._connection.network.ports(device_id=server.id):
                identified_resources[port.id] = port

        for obj in self.servers():
            need_delete = self._service_cleanup_del_res(
                delete_server_and_trunks,
                obj,
                dry_run=dry_run,
                client_status_queue=client_status_queue,
                identified_resources=identified_resources,
                filters=filters,
                resource_evaluation_fn=resource_evaluation_fn,
            )
            if dry_run and need_delete:
                cleanup_server_trunks(obj)

        # We actually need to wait for servers to really disappear, since they
        # might be still holding ports on the subnet
        for server in servers:
            self.wait_for_delete(server)

        for sg_obj in self.server_groups():
            # Do not delete server groups that still have members
            if sg_obj.member_ids:
                continue

            self._service_cleanup_del_res(
                self.delete_server_group,
                sg_obj,
                dry_run=dry_run,
                client_status_queue=client_status_queue,
                identified_resources=identified_resources,
                filters=filters,
                resource_evaluation_fn=resource_evaluation_fn,
            )

    # ====== Server Shares ======

    def create_share_attachment(
        self,
        server: str | _server.Server,
        share: str | resource.Resource,
        **attrs: Any,
    ) -> _server_share.ShareMapping:
        """Create a new share attachment from attributes

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            share is attached to.
        :param share: The value can be the ID of a share or a
            :class:`~openstack.shared_file_system.v2.Share` instance.
        :param attrs: Keyword arguments which will be used to create a
            :class:`~openstack.compute.v2.server_share.ShareMapping`,
            comprised of the properties on the ShareMapping class.

        :returns: The results of create share
        """

        server_id = resource.Resource._get_id(server)
        share_id = resource.Resource._get_id(share)
        return self._create(
            _server_share.ShareMapping,
            server_id=server_id,
            share_id=share_id,
            **attrs,
        )

    def delete_share_attachment(
        self,
        server: str | _server.Server,
        share: str | _server_share.ShareMapping,
        ignore_missing: bool = True,
    ) -> None:
        """Delete a share attachment

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            share is attached to.
        :param share: The value can be the ID of a share or a
            :class:`~openstack.shared_file_system.v2.Share` instance.
        :param ignore_missing: When set to ``False``
            :class:`~openstack.exceptions.NotFoundException` will be
            raised when the resource does not exist.
            When set to ``True``, no exception will be set when
            attempting to delete a nonexistent resource.

        :returns: ``None``
        """
        server_id = resource.Resource._get_id(server)
        share_id = resource.Resource._get_id(share)

        self._delete(
            _server_share.ShareMapping,
            None,
            server_id=server_id,
            id=share_id,
            ignore_missing=ignore_missing,
        )

    def get_share_attachment(
        self,
        server: str | _server.Server,
        share: str | resource.Resource,
    ) -> _server_share.ShareMapping:
        """Get a single share attachment

        :param server: The value can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server` instance that the
            share is attached to.
        :param share: The value can be the ID of a share or a
            :class:`~openstack.shared_file_system.v2.Share` instance.

        :returns: One
            :class:`~openstack.compute.v2.server_share.ShareMapping`
        :raises: :class:`~openstack.exceptions.NotFoundException`
            when no resource can be found.
        """
        server_id = resource.Resource._get_id(server)
        share_id = resource.Resource._get_id(share)

        return self._get(
            _server_share.ShareMapping,
            server_id=server_id,
            id=share_id,
        )

    def share_attachments(
        self,
        server: str | _server.Server,
        **query: Any,
    ) -> Generator[_server_share.ShareMapping, None, None]:
        """Return a generator of share attachments

        :param server: The server can be either the ID of a server or a
            :class:`~openstack.compute.v2.server.Server`.
        :param query: Query parameters

        :returns: A generator of ShareMapping objects
            :class:`~openstack.compute.v2.server_share.ShareMapping`
        """
        server_id = resource.Resource._get_id(server)
        return self._list(
            _server_share.ShareMapping,
            server_id=server_id,
            **query,
        )
