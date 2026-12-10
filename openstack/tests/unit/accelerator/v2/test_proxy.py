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

import warnings

from openstack.accelerator.v2 import _proxy
from openstack.accelerator.v2 import accelerator_request
from openstack.accelerator.v2 import attribute
from openstack.accelerator.v2 import deployable
from openstack.accelerator.v2 import device
from openstack.accelerator.v2 import device_profile
from openstack.tests.unit import test_proxy_base as test_proxy_base
from openstack import warnings as os_warnings


class TestAcceleratorProxy(test_proxy_base.TestProxyBase):
    def setUp(self):
        super().setUp()
        self.proxy = _proxy.Proxy(self.session)


class TestAcceleratorDeployable(TestAcceleratorProxy):
    def test_list_deployables(self):
        self.verify_list(self.proxy.deployables, deployable.Deployable)

    def test_patch_deployable(self):
        self.verify_patch(self.proxy.patch_deployable, deployable.Deployable)

    def test_update_deployable(self):
        patch = [{'op': 'replace', 'path': '/name', 'value': 'new-name'}]
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            self._verify(
                'openstack.accelerator.v2._proxy.Proxy.patch_deployable',
                self.proxy.update_deployable,
                method_args=['deployable-id', patch],
                expected_args=['deployable-id', patch],
                expected_result='result',
            )

        self.assertEqual(1, len(w))
        self.assertEqual(os_warnings.RemovedInSDK50Warning, w[0].category)


class TestAcceleratorDevice(TestAcceleratorProxy):
    def test_list_device(self):
        self.verify_list(self.proxy.devices, device.Device)

    def test_get_device(self):
        self.verify_get(self.proxy.get_device, device.Device)

    def test_enable_device(self):
        self._verify(
            'openstack.accelerator.v2.device.Device.enable',
            self.proxy.enable_device,
            method_args=['value'],
            expected_args=[self.proxy],
        )

    def test_disable_device(self):
        self._verify(
            'openstack.accelerator.v2.device.Device.disable',
            self.proxy.disable_device,
            method_args=['value'],
            expected_args=[self.proxy],
        )

    def test_list_device_profile(self):
        self.verify_list(
            self.proxy.device_profiles, device_profile.DeviceProfile
        )

    def test_create_device_profile(self):
        self.verify_create(
            self.proxy.create_device_profile, device_profile.DeviceProfile
        )

    def test_delete_device_profile(self):
        self.verify_delete(
            self.proxy.delete_device_profile,
            device_profile.DeviceProfile,
            False,
        )

    def test_delete_device_profile_ignore(self):
        self.verify_delete(
            self.proxy.delete_device_profile,
            device_profile.DeviceProfile,
            True,
        )

    def test_get_device_profile(self):
        self.verify_get(
            self.proxy.get_device_profile, device_profile.DeviceProfile
        )


class TestAcceleratorRequest(TestAcceleratorProxy):
    def test_patch_accelerator_request(self):
        self.verify_patch(
            self.proxy.patch_accelerator_request,
            accelerator_request.AcceleratorRequest,
        )

    def test_update_accelerator_request(self):
        patch = [{'op': 'replace', 'path': '/state', 'value': 'Bound'}]
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            self._verify(
                'openstack.accelerator.v2._proxy.Proxy.patch_accelerator_request',
                self.proxy.update_accelerator_request,
                method_args=['accelerator-request-id', patch],
                expected_args=['accelerator-request-id', patch],
                expected_result='result',
            )

        self.assertEqual(1, len(w))
        self.assertEqual(os_warnings.RemovedInSDK50Warning, w[0].category)

    def test_list_accelerator_request(self):
        self.verify_list(
            self.proxy.accelerator_requests,
            accelerator_request.AcceleratorRequest,
        )

    def test_create_accelerator_request(self):
        self.verify_create(
            self.proxy.create_accelerator_request,
            accelerator_request.AcceleratorRequest,
        )

    def test_delete_accelerator_request(self):
        self.verify_delete(
            self.proxy.delete_accelerator_request,
            accelerator_request.AcceleratorRequest,
            False,
        )

    def test_delete_accelerator_request_ignore(self):
        self.verify_delete(
            self.proxy.delete_accelerator_request,
            accelerator_request.AcceleratorRequest,
            True,
        )

    def test_get_accelerator_request(self):
        self.verify_get(
            self.proxy.get_accelerator_request,
            accelerator_request.AcceleratorRequest,
        )


class TestAttribute(TestAcceleratorProxy):
    def test_list_attribute(self):
        self.verify_list(
            self.proxy.attributes,
            attribute.Attribute,
        )

    def test_create_attribute(self):
        self.verify_create(
            self.proxy.create_attribute,
            attribute.Attribute,
        )

    def test_delete_attribute(self):
        self.verify_delete(
            self.proxy.delete_attribute,
            attribute.Attribute,
            False,
        )

    def test_get_attribute(self):
        self.verify_get(
            self.proxy.get_attribute,
            attribute.Attribute,
        )
