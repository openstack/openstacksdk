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

import io
import os.path
import tempfile
from typing import Any, cast
from unittest import mock

import requests

from openstack import exceptions
from openstack.image.v2 import _proxy
from openstack.image.v2 import cache as _cache
from openstack.image.v2 import image as _image
from openstack.image.v2 import image_location as _image_location
from openstack.image.v2 import image_tasks as _image_tasks
from openstack.image.v2 import member as _member
from openstack.image.v2 import metadef_namespace as _metadef_namespace
from openstack.image.v2 import metadef_object as _metadef_object
from openstack.image.v2 import metadef_resource_type as _metadef_resource_type
from openstack.image.v2 import metadef_schema as _metadef_schema
from openstack.image.v2 import schema as _schema
from openstack.image.v2 import service_info as _service_info
from openstack.image.v2 import task as _task
from openstack import proxy as proxy_base
from openstack.tests.unit import base
from openstack.tests.unit.image.v2 import test_image as fake_image
from openstack.tests.unit import test_proxy_base

EXAMPLE = fake_image.EXAMPLE


class FakeResponse:
    def __init__(self, response, status_code=200, headers=None):
        self.body = response
        self.status_code = status_code
        headers = headers if headers else {'content-type': 'application/json'}
        self.headers = requests.structures.CaseInsensitiveDict(headers)

    def json(self):
        return self.body


class TestImageAccept(base.TestCase):
    def setUp(self):
        super().setUp()
        self.use_glance()

    def test_update_image_preserves_unrelated_properties(self):
        image = _image.Image.existing(
            id='image-id',
            cssortid='10',
            cslabel='Ubuntu',
            stores=['rbd'],
        )
        self.register_uris(
            [
                dict(
                    method='PATCH',
                    uri='https://image.example.com/v2/images/image-id',
                    json={
                        'id': 'image-id',
                        'cssortid': '11',
                        'cslabel': 'Ubuntu',
                        'stores': ['rbd'],
                    },
                    validate=dict(
                        json=[
                            {
                                'op': 'replace',
                                'path': '/cssortid',
                                'value': '11',
                            }
                        ]
                    ),
                )
            ]
        )

        cast(_proxy.Proxy, self.cloud.image).update_image(image, cssortid='11')

        self.assert_calls()

    def test_fetch_json_error(self):
        self.register_uris(
            [
                dict(
                    method='GET',
                    uri='https://image.example.com/v2/images/missing',
                    status_code=404,
                    json={
                        'message': 'No image found with ID missing',
                        'code': '404 Not Found',
                        'title': 'Not Found',
                    },
                    validate=dict(headers={'Accept': 'application/json'}),
                ),
            ]
        )
        exc = self.assertRaises(
            exceptions.NotFoundException,
            self.cloud.image.get_image,
            'missing',
        )
        self.assertIn('No image found with ID missing', str(exc))
        self.assert_calls()

    def test_explicit_accept(self):
        headers = {'accept': 'text/html'}
        self.register_uris(
            [
                dict(
                    method='GET',
                    uri='https://image.example.com/v2/images',
                    text='',
                    validate=dict(headers={'Accept': 'text/html'}),
                ),
            ]
        )
        self.cloud.image.get('/images', headers=headers)
        self.assertEqual({'accept': 'text/html'}, headers)
        self.assert_calls()

    def test_additional_accept(self):
        self.register_uris(
            [
                dict(
                    method='GET',
                    uri='https://image.example.com/v2/images',
                    text='',
                    validate=dict(headers={'Accept': 'text/plain'}),
                ),
            ]
        )
        self.cloud.image.additional_headers['Accept'] = 'text/plain'
        self.cloud.image.get('/images')
        self.assert_calls()

    def test_download_accept(self):
        self.register_uris(
            [
                dict(
                    method='GET',
                    uri='https://image.example.com/v2/images/image-id',
                    json={'id': 'image-id'},
                    validate=dict(headers={'Accept': 'application/json'}),
                ),
                dict(
                    method='GET',
                    uri='https://image.example.com/v2/images/image-id/file',
                    content=b'image data',
                    headers={'Content-Type': 'application/octet-stream'},
                    validate=dict(
                        headers={
                            'Accept': (
                                'application/octet-stream, application/json'
                            ),
                        }
                    ),
                ),
            ]
        )
        response = _image.Image(id='image-id').download(self.cloud.image)
        self.assertEqual(b'image data', response.content)
        self.assert_calls()


class TestImageProxy(test_proxy_base.TestProxyBase):
    def setUp(self):
        super().setUp()
        self.proxy = _proxy.Proxy(self.session)
        self.proxy._connection = self.cloud
        self.addCleanup(mock.patch.stopall)


class TestImage(TestImageProxy):
    def test_image_import_no_required_attrs(self):
        # container_format and disk_format are required attrs of the image
        existing_image = _image.Image(id="id")
        self.assertRaises(
            exceptions.InvalidRequest,
            self.proxy.import_image,
            existing_image,
        )

    def test_image_import(self):
        original_image = _image.Image(**EXAMPLE)
        self._verify(
            "openstack.image.v2.image.Image.import_image",
            self.proxy.import_image,
            method_args=[original_image, "method"],
            method_kwargs={
                "uri": "uri",
            },
            expected_args=[self.proxy],
            expected_kwargs={
                "method": "method",
                "store": None,
                "uri": "uri",
                "remote_region": None,
                "remote_image_id": None,
                "remote_service_interface": None,
                "stores": [],
                "all_stores": None,
                "all_stores_must_succeed": None,
            },
        )

    def test_image_create_conflicting_options(self):
        exc = self.assertRaises(
            exceptions.SDKException,
            self.proxy.create_image,
            name='fake',
            filename='fake',
            data='fake',
            container='bare',
            disk_format='raw',
        )
        self.assertIn('filename and data are mutually exclusive', str(exc))

    def test_image_create(self):
        self.verify_create(
            self.proxy.create_image,
            _image.Image,
            method_kwargs={
                'name': 'fake',
                'disk_format': 'fake_dformat',
                'container_format': 'fake_cformat',
                'allow_duplicates': True,
                'is_protected': True,
            },
            expected_kwargs={
                'name': 'fake',
                'disk_format': 'fake_dformat',
                'container_format': 'fake_cformat',
                'is_protected': True,
                'owner_specified.openstack.md5': '',
                'owner_specified.openstack.object': 'images/fake',
                'owner_specified.openstack.sha256': '',
            },
        )

    def test_image_create_file_as_name(self):
        # if we pass a filename as an image name, we should upload the file
        # itself (and use the upload flow)
        with tempfile.NamedTemporaryFile() as tmpfile:
            name = os.path.basename(tmpfile.name)
            self._verify(
                'openstack.image.v2._proxy.Proxy._upload_image',
                self.proxy.create_image,
                method_kwargs={
                    'name': tmpfile.name,
                    'allow_duplicates': True,
                },
                expected_args=[
                    name,
                ],
                expected_kwargs={
                    'filename': tmpfile.name,
                    'data': None,
                    'meta': {},
                    'wait': False,
                    'timeout': 3600,
                    'validate_checksum': False,
                    'use_import': False,
                    'stores': None,
                    'import_method': None,
                    'uri': None,
                    'remote_region': None,
                    'remote_image_id': None,
                    'remote_service_interface': None,
                    'all_stores': None,
                    'all_stores_must_succeed': None,
                    'size': None,
                    'disk_format': 'qcow2',
                    'container_format': 'bare',
                    'properties': {
                        'owner_specified.openstack.md5': '',
                        'owner_specified.openstack.object': f'images/{name}',
                        'owner_specified.openstack.sha256': '',
                    },
                },
            )

        # but not if we use a directory...
        with tempfile.TemporaryDirectory() as tmpdir:
            self.verify_create(
                self.proxy.create_image,
                _image.Image,
                method_kwargs={
                    'name': tmpdir,
                    'allow_duplicates': True,
                },
                expected_kwargs={
                    'container_format': 'bare',
                    'disk_format': 'qcow2',
                    'name': tmpdir,
                    'owner_specified.openstack.md5': '',
                    'owner_specified.openstack.object': f'images/{tmpdir}',
                    'owner_specified.openstack.sha256': '',
                },
            )

    def test_image_create_checksum_match(self):
        fake_image = _image.Image(
            id="fake",
            properties={
                self.proxy._IMAGE_MD5_KEY: 'fake_md5',
                self.proxy._IMAGE_SHA256_KEY: 'fake_sha256',
            },
        )
        mock.patch.object(
            self.proxy, 'find_image', return_value=fake_image
        ).start()

        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        res = self.proxy.create_image(
            name='fake', md5='fake_md5', sha256='fake_sha256'
        )
        self.assertEqual(fake_image, res)
        mock_upload.assert_not_called()

    def test_upload_image_put_conflict_does_not_delete(self):
        # a 409 means another request (e.g. a proxy replaying the PUT) is
        # already writing the image, so it must not be deleted
        image = _image.Image(id='fake', status='queued')

        with (
            mock.patch.object(self.proxy, '_create', return_value=image),
            mock.patch.object(
                _image.Image,
                'upload',
                side_effect=exceptions.ConflictException('conflict'),
            ),
            mock.patch.object(self.proxy, 'delete_image') as mock_delete,
        ):
            self.assertRaises(
                exceptions.ConflictException,
                self.proxy._upload_image_put,
                'fake',
                None,
                data=io.BytesIO(b'data'),
                meta=None,
                validate_checksum=False,
            )

        mock_delete.assert_not_called()

    def test_upload_image_put_stage_conflict_does_not_delete(self):
        image = _image.Image(id='fake', status='queued')
        image.image_import_methods = ['glance-direct']

        with (
            mock.patch.object(self.proxy, '_create', return_value=image),
            mock.patch.object(
                _image.Image,
                'stage',
                side_effect=exceptions.ConflictException('conflict'),
            ),
            mock.patch.object(self.proxy, 'delete_image') as mock_delete,
        ):
            self.assertRaises(
                exceptions.ConflictException,
                self.proxy._upload_image_put,
                'fake',
                None,
                data=io.BytesIO(b'data'),
                meta=None,
                validate_checksum=False,
                use_import=True,
            )

        mock_delete.assert_not_called()

    def test_upload_image_put_import_conflict_does_not_delete(self):
        image = _image.Image(id='fake', status='queued')
        image.image_import_methods = ['glance-direct']

        with (
            mock.patch.object(self.proxy, '_create', return_value=image),
            mock.patch.object(_image.Image, 'stage'),
            mock.patch.object(
                self.proxy,
                'import_image',
                side_effect=exceptions.ConflictException('conflict'),
            ),
            mock.patch.object(self.proxy, 'delete_image') as mock_delete,
        ):
            self.assertRaises(
                exceptions.ConflictException,
                self.proxy._upload_image_put,
                'fake',
                None,
                data=io.BytesIO(b'data'),
                meta=None,
                validate_checksum=False,
                use_import=True,
            )

        mock_delete.assert_not_called()

    def test_upload_image_put_other_error_deletes(self):
        image = _image.Image(id='fake', status='queued')

        with (
            mock.patch.object(self.proxy, '_create', return_value=image),
            mock.patch.object(
                _image.Image,
                'upload',
                side_effect=exceptions.HttpException('boom'),
            ),
            mock.patch.object(self.proxy, 'delete_image') as mock_delete,
        ):
            self.assertRaises(
                exceptions.HttpException,
                self.proxy._upload_image_put,
                'fake',
                None,
                data=io.BytesIO(b'data'),
                meta=None,
                validate_checksum=False,
            )

        mock_delete.assert_called_once_with('fake')

    def test_image_create_checksum_mismatch(self):
        fake_image = _image.Image(
            id="fake",
            properties={
                self.proxy._IMAGE_MD5_KEY: 'fake_md5',
                self.proxy._IMAGE_SHA256_KEY: 'fake_sha256',
            },
        )
        mock.patch.object(
            self.proxy, 'find_image', return_value=fake_image
        ).start()

        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        self.proxy.create_image(
            name='fake', data=b'fake', md5='fake2_md5', sha256='fake2_sha256'
        )
        mock_upload.assert_called()

    def test_image_create_allow_duplicates_find_not_called(self):
        mock_find = mock.patch.object(self.proxy, 'find_image').start()

        mock.patch.object(self.proxy, '_upload_image').start()

        self.proxy.create_image(
            name='fake',
            data=b'fake',
            allow_duplicates=True,
        )

        mock_find.assert_not_called()

    def test_image_create_validate_checksum_data_binary(self):
        """Pass real data as binary"""
        mock_find = mock.patch.object(self.proxy, 'find_image').start()

        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        self.proxy.create_image(
            name='fake',
            data=b'fake',
            validate_checksum=True,
            container='bare',
            disk_format='raw',
        )

        mock_find.assert_called_with('fake')

        mock_upload.assert_called_with(
            'fake',
            container_format='bare',
            disk_format='raw',
            filename=None,
            data=b'fake',
            meta={},
            properties={
                self.proxy._IMAGE_MD5_KEY: '144c9defac04969c7bfad8efaa8ea194',
                self.proxy._IMAGE_SHA256_KEY: 'b5d54c39e66671c9731b9f471e585d8262cd4f54963f0c93082d8dcf334d4c78',  # noqa: E501
                self.proxy._IMAGE_OBJECT_KEY: 'bare/fake',
            },
            timeout=3600,
            validate_checksum=True,
            use_import=False,
            import_method=None,
            uri=None,
            remote_region=None,
            remote_image_id=None,
            remote_service_interface=None,
            stores=None,
            all_stores=None,
            all_stores_must_succeed=None,
            size=None,
            wait=False,
        )

    def test_image_create_validate_checksum_data_not_binary(self):
        self.assertRaises(
            exceptions.SDKException,
            self.proxy.create_image,
            name='fake',
            data=io.StringIO(),
            validate_checksum=True,
            container='bare',
            disk_format='raw',
        )

    def test_image_create_data_binary(self):
        """Pass binary file-like object"""
        mock.patch.object(self.proxy, 'find_image').start()

        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        data = io.BytesIO(b'\0\0')

        self.proxy.create_image(
            name='fake',
            data=data,
            validate_checksum=False,
            container='bare',
            disk_format='raw',
        )

        mock_upload.assert_called_with(
            'fake',
            container_format='bare',
            disk_format='raw',
            filename=None,
            data=data,
            meta={},
            properties={
                self.proxy._IMAGE_MD5_KEY: '',
                self.proxy._IMAGE_SHA256_KEY: '',
                self.proxy._IMAGE_OBJECT_KEY: 'bare/fake',
            },
            timeout=3600,
            validate_checksum=False,
            use_import=False,
            import_method=None,
            uri=None,
            remote_region=None,
            remote_image_id=None,
            remote_service_interface=None,
            stores=None,
            all_stores=None,
            all_stores_must_succeed=None,
            size=None,
            wait=False,
        )

    def test_image_create_protected(self):
        mock.patch.object(self.proxy, 'find_image').start()

        created_image = mock.Mock(spec=_image.Image(id="id"))
        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.return_value = created_image
        mock_create.return_value.image_import_methods = []

        created_image.upload = mock.Mock()
        created_image.upload.return_value = FakeResponse(
            response="", status_code=200
        )

        properties: dict[str, Any] = {"is_protected": True}

        self.proxy.create_image(
            name="fake",
            data="data",
            container_format="bare",
            disk_format="raw",
            **properties,
        )

        _, kwargs = mock_create.call_args
        self.assertEqual(kwargs["is_protected"], True)

    def test_image_create_with_stores(self):
        mock_find = mock.patch.object(self.proxy, 'find_image').start()
        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        self.proxy.create_image(
            name='fake',
            data=b'fake',
            container='bare',
            disk_format='raw',
            use_import=True,
            stores=['cinder', 'swift'],
        )

        mock_find.assert_called_with('fake')

        mock_upload.assert_called_with(
            'fake',
            container_format='bare',
            disk_format='raw',
            filename=None,
            data=b'fake',
            meta={},
            properties={
                self.proxy._IMAGE_MD5_KEY: '',
                self.proxy._IMAGE_SHA256_KEY: '',
                self.proxy._IMAGE_OBJECT_KEY: 'bare/fake',
            },
            timeout=3600,
            validate_checksum=False,
            use_import=True,
            import_method=None,
            uri=None,
            remote_region=None,
            remote_image_id=None,
            remote_service_interface=None,
            stores=['cinder', 'swift'],
            all_stores=None,
            all_stores_must_succeed=None,
            wait=False,
            size=None,
        )

    def test_image_create_with_all_stores(self):
        mock_find = mock.patch.object(self.proxy, 'find_image').start()
        mock_upload = mock.patch.object(self.proxy, '_upload_image').start()

        self.proxy.create_image(
            name='fake',
            data=b'fake',
            container='bare',
            disk_format='raw',
            use_import=True,
            all_stores=True,
            all_stores_must_succeed=True,
        )

        mock_find.assert_called_with('fake')

        mock_upload.assert_called_with(
            'fake',
            container_format='bare',
            disk_format='raw',
            filename=None,
            data=b'fake',
            meta={},
            properties={
                self.proxy._IMAGE_MD5_KEY: '',
                self.proxy._IMAGE_SHA256_KEY: '',
                self.proxy._IMAGE_OBJECT_KEY: 'bare/fake',
            },
            timeout=3600,
            validate_checksum=False,
            use_import=True,
            import_method=None,
            uri=None,
            remote_region=None,
            remote_image_id=None,
            remote_service_interface=None,
            stores=None,
            all_stores=True,
            all_stores_must_succeed=True,
            size=None,
            wait=False,
        )

    def test_image_upload_no_args(self):
        # container_format and disk_format are required args
        self.assertRaises(exceptions.InvalidRequest, self.proxy.upload_image)

    def test_image_upload(self):
        # NOTE: This doesn't use any of the base class verify methods
        # because it ends up making two separate calls to complete the
        # operation.
        created_image = mock.Mock(spec=_image.Image(id="id"))

        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.return_value = created_image

        rv = self.proxy.upload_image(
            data="data", container_format="x", disk_format="y", name="z"
        )

        mock_create.assert_called_with(
            _image.Image,
            container_format="x",
            disk_format="y",
            name="z",
        )
        created_image.upload.assert_called_with(self.proxy, size=None)
        self.assertEqual(rv, created_image)

    def test_image_upload_positional_args(self):
        """Test upload_image with positional arguments only"""
        created_image = mock.Mock(spec=_image.Image(id="id"))

        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.return_value = created_image

        # Call with positional args for container_format, disk_format, data
        rv = self.proxy.upload_image("bare", "qcow2", "imagedata")

        mock_create.assert_called_with(
            _image.Image,
            container_format="bare",
            disk_format="qcow2",
        )
        created_image.upload.assert_called_with(self.proxy, size=None)
        self.assertEqual(rv, created_image)
        self.assertEqual(created_image.data, "imagedata")

    def test_image_upload_keyword_args(self):
        """Test upload_image with keyword arguments only"""
        created_image = mock.Mock(spec=_image.Image(id="id"))

        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.return_value = created_image

        rv = self.proxy.upload_image(
            container_format="bare",
            disk_format="qcow2",
            data="imagedata",
            name="test-image",
            visibility="public",
        )

        mock_create.assert_called_with(
            _image.Image,
            container_format="bare",
            disk_format="qcow2",
            name="test-image",
            visibility="public",
        )
        created_image.upload.assert_called_with(self.proxy, size=None)
        self.assertEqual(rv, created_image)
        self.assertEqual(created_image.data, "imagedata")

    def test_image_upload_mixed_args(self):
        """Test upload_image with both positional and keyword arguments"""
        created_image = mock.Mock(spec=_image.Image(id="id"))

        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.return_value = created_image

        # Positional: container_format, disk_format
        # Keyword: data, name, tags
        rv = self.proxy.upload_image(
            "bare",
            "qcow2",
            data="imagedata",
            name="test-image",
            tags=["tag1", "tag2"],
        )

        mock_create.assert_called_with(
            _image.Image,
            container_format="bare",
            disk_format="qcow2",
            name="test-image",
            tags=["tag1", "tag2"],
        )
        created_image.upload.assert_called_with(self.proxy, size=None)
        self.assertEqual(rv, created_image)
        self.assertEqual(created_image.data, "imagedata")

    def test_image_add_location_no_url(self):
        image = _image.Image(id="id", status="queued")

        self.assertRaises(
            exceptions.InvalidRequest, self.proxy.add_image_location, image, ''
        )

    def test_image_add_location_with_url(self):
        url = 'http://spam.com/'
        self.verify_create(
            self.proxy.add_image_location,
            _image_location.ImageLocation,
            method_kwargs={'image': 'test_id', 'url': url},
            expected_kwargs={
                'image_id': 'test_id',
                'url': url,
                'validation_data': {},
            },
        )

    def test_image_add_location_with_validation_data(self):
        url = 'http://spam.com/'
        validation_data = {
            'os_hash_algo': 'sha512',
            'os_hash_value': 'abc123',
        }
        self.verify_create(
            self.proxy.add_image_location,
            _image_location.ImageLocation,
            method_kwargs={
                'image': 'test_id',
                'url': url,
                'validation_data': validation_data,
            },
            expected_kwargs={
                'image_id': 'test_id',
                'url': url,
                'validation_data': validation_data,
            },
        )

    def test_image_locations(self):
        self.verify_list(
            self.proxy.image_locations,
            _image_location.ImageLocation,
            method_kwargs={'image': 'test_id'},
            expected_kwargs={'image_id': 'test_id'},
        )

    def test_image_download(self):
        original_image = _image.Image(**EXAMPLE)

        test_data: list[dict[str, Any]] = [
            {
                'name': 'Without store preferences',
                'store_preferences': None,
            },
            {
                'name': 'With store preferences',
                'store_preferences': ['ceph', 's3'],
            },
        ]

        for data in test_data:
            with self.subTest(msg=data['name']):
                self._verify(
                    'openstack.image.v2.image.Image.download',
                    self.proxy.download_image,
                    method_args=[original_image],
                    method_kwargs={
                        'output': 'some_output',
                        'chunk_size': 1,
                        'stream': True,
                        'store_preferences': data['store_preferences'],
                    },
                    expected_args=[self.proxy],
                    expected_kwargs={
                        'output': 'some_output',
                        'chunk_size': 1,
                        'stream': True,
                        'store_preferences': data['store_preferences'],
                    },
                )

    @mock.patch("openstack.image.v2.image.Image.fetch")
    def test_image_stage(self, mock_fetch):
        image = _image.Image(id="id", status="queued")
        mock_stage = mock.patch.object(image, 'stage').start()

        self.proxy.stage_image(image)
        mock_fetch.assert_called()
        mock_stage.assert_called_with(self.proxy, size=None)

    @mock.patch("openstack.image.v2.image.Image.fetch")
    def test_image_stage_with_data(self, mock_fetch):
        image = _image.Image(id="id", status="queued")
        mock_stage = mock.patch.object(image, 'stage').start()
        mock_fetch.return_value = image

        rv = self.proxy.stage_image(image, data="data")

        mock_stage.assert_called_with(self.proxy, size=None)
        mock_fetch.assert_called()
        self.assertEqual(rv.data, "data")

    def test_image_stage_conflicting_options(self):
        image = _image.Image(id="id", status="queued")
        mock_stage = mock.patch.object(image, 'stage').start()

        exc = self.assertRaises(
            exceptions.SDKException,
            self.proxy.stage_image,
            image,
            filename='foo',
            data='data',
        )
        self.assertIn(
            'filename and data are mutually exclusive',
            str(exc),
        )
        mock_stage.assert_not_called()

    def test_image_stage_wrong_status(self):
        image = _image.Image(id="id", status="active")
        mock_stage = mock.patch.object(image, 'stage').start()

        exc = self.assertRaises(
            exceptions.SDKException,
            self.proxy.stage_image,
            image,
            data="data",
        )
        self.assertIn(
            'Image stage is only possible for images in the queued state.',
            str(exc),
        )
        mock_stage.assert_not_called()

    def test_image_delete(self):
        self.verify_delete(self.proxy.delete_image, _image.Image, False)

    def test_image_delete__ignore(self):
        self.verify_delete(self.proxy.delete_image, _image.Image, True)

    def test_delete_image__from_store(self):
        store = _service_info.Store(id='fast', is_default=True)
        mock_delete = mock.patch.object(store, 'delete_image').start()
        image = _image.Image(id="id", status="queued")

        self.proxy.delete_image(image, store=store)

        mock_delete.assert_called_with(
            self.proxy,
            image,
            ignore_missing=True,
        )

    @mock.patch("openstack.resource.Resource._translate_response")
    @mock.patch("openstack.proxy.Proxy._get")
    @mock.patch("openstack.image.v2.image.Image.commit")
    def test_image_update(
        self, mock_commit_image, mock_get_image, mock_transpose
    ):
        original_image = _image.Image(**EXAMPLE)
        mock_get_image.return_value = original_image
        EXAMPLE['name'] = 'fake_name'
        updated_image = _image.Image(**EXAMPLE)
        mock_commit_image.return_value = updated_image.to_dict()
        result = self.proxy.update_image(
            original_image, **updated_image.to_dict()
        )
        self.assertEqual('fake_name', result.get('name'))

    def test_image_get(self):
        self.verify_get(self.proxy.get_image, _image.Image)

    def test_images(self):
        self.verify_list(self.proxy.images, _image.Image)

    def test_add_tag(self):
        self._verify(
            "openstack.image.v2.image.Image.add_tag",
            self.proxy.add_tag,
            method_args=["image", "tag"],
            expected_args=[self.proxy, "tag"],
        )

    def test_remove_tag(self):
        self._verify(
            "openstack.image.v2.image.Image.remove_tag",
            self.proxy.remove_tag,
            method_args=["image", "tag"],
            expected_args=[self.proxy, "tag"],
        )

    def test_deactivate_image(self):
        self._verify(
            "openstack.image.v2.image.Image.deactivate",
            self.proxy.deactivate_image,
            method_args=["image"],
            expected_args=[self.proxy],
        )

    def test_reactivate_image(self):
        self._verify(
            "openstack.image.v2.image.Image.reactivate",
            self.proxy.reactivate_image,
            method_args=["image"],
            expected_args=[self.proxy],
        )

    def test_image_tasks(self):
        self.verify_list(
            self.proxy.image_tasks,
            _image_tasks.ImageTasks,
            method_kwargs={'image': 'image_1'},
            expected_kwargs={'image_id': 'image_1'},
        )


class TestMember(TestImageProxy):
    def test_member_create(self):
        self.verify_create(
            self.proxy.add_member,
            _member.Member,
            method_kwargs={"image": "test_id"},
            expected_kwargs={"image_id": "test_id"},
        )

    def test_member_delete(self):
        self._verify(
            "openstack.proxy.Proxy._delete",
            self.proxy.remove_member,
            method_args=["member_id"],
            method_kwargs={"image": "image_id", "ignore_missing": False},
            expected_args=[_member.Member, None],
            expected_kwargs={
                "member_id": "member_id",
                "image_id": "image_id",
                "ignore_missing": False,
            },
        )

    def test_member_delete_ignore(self):
        self._verify(
            "openstack.proxy.Proxy._delete",
            self.proxy.remove_member,
            method_args=["member_id"],
            method_kwargs={"image": "image_id"},
            expected_args=[_member.Member, None],
            expected_kwargs={
                "member_id": "member_id",
                "image_id": "image_id",
                "ignore_missing": True,
            },
        )

    def test_member_update(self):
        self._verify(
            "openstack.proxy.Proxy._update",
            self.proxy.update_member,
            method_args=['member_id', 'image_id'],
            expected_args=[_member.Member, None],
            expected_kwargs={'member_id': 'member_id', 'image_id': 'image_id'},
        )

    def test_member_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_member,
            method_args=['member_id'],
            method_kwargs={"image": "image_id"},
            expected_args=[_member.Member],
            expected_kwargs={'member_id': 'member_id', 'image_id': 'image_id'},
        )

    def test_member_find(self):
        self._verify(
            "openstack.proxy.Proxy._find",
            self.proxy.find_member,
            method_args=['member_id'],
            method_kwargs={"image": "image_id"},
            expected_args=[_member.Member, "member_id"],
            expected_kwargs={'ignore_missing': True, 'image_id': 'image_id'},
        )

    def test_members(self):
        self.verify_list(
            self.proxy.members,
            _member.Member,
            method_kwargs={'image': 'image_1'},
            expected_kwargs={'image_id': 'image_1'},
        )


class TestMetadefNamespace(TestImageProxy):
    def test_metadef_namespace_create(self):
        self.verify_create(
            self.proxy.create_metadef_namespace,
            _metadef_namespace.MetadefNamespace,
        )

    def test_metadef_namespace_delete(self):
        self.verify_delete(
            self.proxy.delete_metadef_namespace,
            _metadef_namespace.MetadefNamespace,
            False,
        )

    def test_metadef_namespace_delete__ignore(self):
        self.verify_delete(
            self.proxy.delete_metadef_namespace,
            _metadef_namespace.MetadefNamespace,
            True,
        )

    def test_metadef_namespace_get(self):
        self.verify_get(
            self.proxy.get_metadef_namespace,
            _metadef_namespace.MetadefNamespace,
        )

    def test_metadef_namespaces(self):
        self.verify_list(
            self.proxy.metadef_namespaces,
            _metadef_namespace.MetadefNamespace,
        )

    def test_metadef_namespace_update(self):
        # we're (intentionally) adding an additional field, 'namespace', to the
        # request body
        self.verify_update(
            self.proxy.update_metadef_namespace,
            _metadef_namespace.MetadefNamespace,
            method_kwargs={'is_protected': True},
            expected_kwargs={'namespace': 'resource_id', 'is_protected': True},
        )


class TestMetadefObject(TestImageProxy):
    def test_create_metadef_object(self):
        self.verify_create(
            self.proxy.create_metadef_object,
            _metadef_object.MetadefObject,
            method_kwargs={"namespace": "test_namespace_name"},
            expected_kwargs={"namespace_name": "test_namespace_name"},
        )

    def test_get_metadef_object(self):
        self.verify_get(
            self.proxy.get_metadef_object,
            _metadef_object.MetadefObject,
            method_kwargs={"namespace": "test_namespace_name"},
            expected_kwargs={
                "namespace_name": "test_namespace_name",
                'name': 'resource_id',
            },
            expected_args=[],
        )

    def test_metadef_objects(self):
        self.verify_list(
            self.proxy.metadef_objects,
            _metadef_object.MetadefObject,
            method_kwargs={"namespace": "test_namespace_name"},
            expected_kwargs={"namespace_name": "test_namespace_name"},
        )

    def test_update_metadef_object(self):
        self._verify(
            "openstack.proxy.Proxy._update",
            self.proxy.update_metadef_object,
            method_args=["test_metadef_object", "test_namespace_name"],
            method_kwargs={"name": "new_object"},
            expected_args=[
                _metadef_object.MetadefObject,
                'test_metadef_object',
            ],
            expected_kwargs={
                "name": "new_object",
                "namespace_name": "test_namespace_name",
            },
        )

    def test_delete_metadef_object(self):
        self.verify_delete(
            self.proxy.delete_metadef_object,
            _metadef_object.MetadefObject,
            False,
            method_kwargs={"namespace": "test_namespace_name"},
            expected_kwargs={"namespace_name": "test_namespace_name"},
        )

    @mock.patch.object(proxy_base.Proxy, '_get_resource')
    def test_delete_all_metadef_objects(self, mock_get_resource):
        fake_object = _metadef_namespace.MetadefNamespace()
        mock_get_resource.return_value = fake_object
        self._verify(
            "openstack.image.v2.metadef_namespace.MetadefNamespace.delete_all_objects",
            self.proxy.delete_all_metadef_objects,
            method_args=['test_namespace'],
            expected_args=[self.proxy],
        )
        mock_get_resource.assert_called_once_with(
            _metadef_namespace.MetadefNamespace, 'test_namespace'
        )


class TestMetadefResourceType(TestImageProxy):
    def test_metadef_resource_types(self):
        self.verify_list(
            self.proxy.metadef_resource_types,
            _metadef_resource_type.MetadefResourceType,
        )


class TestMetadefResourceTypeAssociation(TestImageProxy):
    def test_create_metadef_resource_type_association(self):
        self.verify_create(
            self.proxy.create_metadef_resource_type_association,
            _metadef_resource_type.MetadefResourceTypeAssociation,
            method_kwargs={'metadef_namespace': 'namespace_name'},
            expected_kwargs={'namespace_name': 'namespace_name'},
        )

    def test_delete_metadef_resource_type_association(self):
        self.verify_delete(
            self.proxy.delete_metadef_resource_type_association,
            _metadef_resource_type.MetadefResourceTypeAssociation,
            False,
            method_kwargs={'metadef_namespace': 'namespace_name'},
            expected_kwargs={'namespace_name': 'namespace_name'},
        )

    def test_delete_metadef_resource_type_association_ignore(self):
        self.verify_delete(
            self.proxy.delete_metadef_resource_type_association,
            _metadef_resource_type.MetadefResourceTypeAssociation,
            True,
            method_kwargs={'metadef_namespace': 'namespace_name'},
            expected_kwargs={'namespace_name': 'namespace_name'},
        )

    def test_metadef_resource_type_associations(self):
        self.verify_list(
            self.proxy.metadef_resource_type_associations,
            _metadef_resource_type.MetadefResourceTypeAssociation,
            method_kwargs={'metadef_namespace': 'namespace_name'},
            expected_kwargs={'namespace_name': 'namespace_name'},
        )


class TestSchema(TestImageProxy):
    def test_images_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_images_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/images',
                'requires_id': False,
            },
        )

    def test_image_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_image_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/image',
                'requires_id': False,
            },
        )

    def test_members_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_members_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/members',
                'requires_id': False,
            },
        )

    def test_member_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_member_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/member',
                'requires_id': False,
            },
        )


class TestTask(TestImageProxy):
    def test_task_get(self):
        self.verify_get(self.proxy.get_task, _task.Task)

    def test_tasks(self):
        self.verify_list(self.proxy.tasks, _task.Task)

    def test_task_create(self):
        self.verify_create(self.proxy.create_task, _task.Task)

    def test_wait_for_task_immediate_status(self):
        status = 'success'
        res = _task.Task(id='1234', status=status)

        result = self.proxy.wait_for_task(res, status, ["failure"], 0.01, 0.1)

        self.assertEqual(res, result)

    def test_wait_for_task_immediate_status_case(self):
        status = "SUCcess"
        res = _task.Task(id='1234', status=status)

        result = self.proxy.wait_for_task(res, status, ["failure"], 0.01, 0.1)

        self.assertEqual(res, result)

    def test_wait_for_task_error_396(self):
        # Ensure we create a new task when we get 396 error
        res = _task.Task(
            id='id',
            status='waiting',
            type='some_type',
            input='some_input',
            result='some_result',
        )

        mock_fetch = mock.Mock()
        mock_fetch.side_effect = [
            _task.Task(
                id='id',
                status='failure',
                type='some_type',
                input='some_input',
                result='some_result',
                message=_proxy._IMAGE_ERROR_396,
            ),
            _task.Task(id='fake', status='waiting'),
            _task.Task(id='fake', status='success'),
        ]

        mock_create = mock.patch.object(self.proxy, '_create').start()
        mock_create.side_effect = [_task.Task(id='fake', status='success')]

        with mock.patch.object(_task.Task, 'fetch', mock_fetch):
            result = self.proxy.wait_for_task(res, interval=0.01, wait=0.5)

            self.assertEqual('success', result.status)

            mock_create.assert_called_with(
                mock.ANY, input=res.input, type=res.type
            )

    def test_wait_for_task_wait(self):
        res = _task.Task(id='id', status='waiting')

        mock_fetch = mock.Mock()
        mock_fetch.side_effect = [
            _task.Task(id='id', status='waiting'),
            _task.Task(id='id', status='waiting'),
            _task.Task(id='id', status='success'),
        ]

        with mock.patch.object(_task.Task, 'fetch', mock_fetch):
            result = self.proxy.wait_for_task(res, interval=0.01, wait=0.5)

            self.assertEqual('success', result.status)

    def test_tasks_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_tasks_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/tasks',
                'requires_id': False,
            },
        )

    def test_task_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_task_schema,
            expected_args=[_schema.Schema],
            expected_kwargs={
                'base_path': '/schemas/task',
                'requires_id': False,
            },
        )


class TestMisc(TestImageProxy):
    def test_stores(self):
        self.verify_list(self.proxy.stores, _service_info.Store)

    def test_import_info(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_import_info,
            method_args=[],
            method_kwargs={},
            expected_args=[_service_info.Import],
            expected_kwargs={
                'requires_id': False,
                'base_path': '/info/import',
            },
        )

    def test_import_info_detail(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_import_info,
            method_args=[],
            method_kwargs={'detail': True},
            expected_args=[_service_info.Import],
            expected_kwargs={
                'requires_id': False,
                'base_path': '/info/import/detail',
            },
        )


class TestMetadefSchema(TestImageProxy):
    def test_metadef_namespace_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_namespace_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/namespace',
                'requires_id': False,
            },
        )

    def test_metadef_namespaces_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_namespaces_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/namespaces',
                'requires_id': False,
            },
        )

    def test_metadef_resource_type_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_resource_type_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/resource_type',
                'requires_id': False,
            },
        )

    def test_metadef_resource_types_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_resource_types_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/resource_types',
                'requires_id': False,
            },
        )

    def test_metadef_object_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_object_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/object',
                'requires_id': False,
            },
        )

    def test_metadef_objects_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_objects_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/objects',
                'requires_id': False,
            },
        )

    def test_metadef_property_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_property_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/property',
                'requires_id': False,
            },
        )

    def test_metadef_properties_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_properties_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/properties',
                'requires_id': False,
            },
        )

    def test_metadef_tag_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_tag_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/tag',
                'requires_id': False,
            },
        )

    def test_metadef_tags_schema_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_metadef_tags_schema,
            expected_args=[_metadef_schema.MetadefSchema],
            expected_kwargs={
                'base_path': '/schemas/metadefs/tags',
                'requires_id': False,
            },
        )


class TestCache(TestImageProxy):
    def test_image_cache_get(self):
        self._verify(
            "openstack.proxy.Proxy._get",
            self.proxy.get_image_cache,
            expected_args=[_cache.Cache],
            expected_kwargs={'requires_id': False},
        )

    def test_cache_image_delete(self):
        self.verify_delete(
            self.proxy.cache_delete_image,
            _cache.Cache,
        )

    @mock.patch.object(proxy_base.Proxy, '_get_resource')
    def test_image_queue(self, mock_get_resource):
        fake_cache = _cache.Cache()
        mock_get_resource.return_value = fake_cache
        self._verify(
            "openstack.image.v2.cache.Cache.queue",
            self.proxy.queue_image,
            method_args=['image-id'],
            expected_args=[self.proxy, 'image-id'],
        )
        mock_get_resource.assert_called_once_with(_cache.Cache, None)

    @mock.patch.object(proxy_base.Proxy, '_get_resource')
    def test_image_clear_cache(self, mock_get_resource):
        fake_cache = _cache.Cache()
        mock_get_resource.return_value = fake_cache
        self._verify(
            "openstack.image.v2.cache.Cache.clear",
            self.proxy.clear_cache,
            method_args=['both'],
            expected_args=[self.proxy, 'both'],
        )
        mock_get_resource.assert_called_once_with(_cache.Cache, None)

        mock_get_resource.reset_mock()
        self._verify(
            "openstack.image.v2.cache.Cache.clear",
            self.proxy.clear_cache,
            method_args=[],
            expected_args=[self.proxy, 'both'],
        )
        mock_get_resource.assert_called_once_with(_cache.Cache, None)

    def test_cached_image_nodes(self):
        self._verify(
            "openstack.image.v2.cache.Cache.image_nodes",
            self.proxy.cached_image_nodes,
            method_args=['image-id'],
            expected_args=[self.proxy, 'image-id'],
        )

    def test_clean_cache(self):
        self._verify(
            "openstack.image.v2.cache.Cache.clean",
            self.proxy.clean_cache,
            expected_args=[self.proxy],
        )

    def test_prune_cache(self):
        expected = {
            'total_files_pruned': 2,
            'total_bytes_pruned': 1024,
        }
        self._verify(
            "openstack.image.v2.cache.Cache.prune",
            self.proxy.prune_cache,
            expected_args=[self.proxy],
            expected_result=expected,
        )
