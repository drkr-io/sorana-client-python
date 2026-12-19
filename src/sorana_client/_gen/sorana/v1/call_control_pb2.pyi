from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class EndpointPurpose(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ENDPOINT_PURPOSE_UNSPECIFIED: _ClassVar[EndpointPurpose]
    ENDPOINT_PURPOSE_PUBLISH: _ClassVar[EndpointPurpose]
    ENDPOINT_PURPOSE_SUBSCRIBE: _ClassVar[EndpointPurpose]

class EncryptionMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ENCRYPTION_MODE_UNSPECIFIED: _ClassVar[EncryptionMode]
    ENCRYPTION_MODE_NONE: _ClassVar[EncryptionMode]
    ENCRYPTION_MODE_GCM: _ClassVar[EncryptionMode]
ENDPOINT_PURPOSE_UNSPECIFIED: EndpointPurpose
ENDPOINT_PURPOSE_PUBLISH: EndpointPurpose
ENDPOINT_PURPOSE_SUBSCRIBE: EndpointPurpose
ENCRYPTION_MODE_UNSPECIFIED: EncryptionMode
ENCRYPTION_MODE_NONE: EncryptionMode
ENCRYPTION_MODE_GCM: EncryptionMode

class AttachRequest(_message.Message):
    __slots__ = ("join_descriptor", "metadata")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    JOIN_DESCRIPTOR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    join_descriptor: JoinDescriptor
    metadata: _containers.ScalarMap[str, str]
    def __init__(self, join_descriptor: _Optional[_Union[JoinDescriptor, _Mapping]] = ..., metadata: _Optional[_Mapping[str, str]] = ...) -> None: ...

class AttachResponse(_message.Message):
    __slots__ = ("session_id",)
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    def __init__(self, session_id: _Optional[str] = ...) -> None: ...

class DetachRequest(_message.Message):
    __slots__ = ("session_id",)
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    def __init__(self, session_id: _Optional[str] = ...) -> None: ...

class DetachResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class UpdateKeysRequest(_message.Message):
    __slots__ = ("session_id", "keys")
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    KEYS_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    keys: _containers.RepeatedCompositeFieldContainer[MediaKey]
    def __init__(self, session_id: _Optional[str] = ..., keys: _Optional[_Iterable[_Union[MediaKey, _Mapping]]] = ...) -> None: ...

class UpdateKeysResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class JoinDescriptor(_message.Message):
    __slots__ = ("endpoints", "encryption_mode", "keys")
    ENDPOINTS_FIELD_NUMBER: _ClassVar[int]
    ENCRYPTION_MODE_FIELD_NUMBER: _ClassVar[int]
    KEYS_FIELD_NUMBER: _ClassVar[int]
    endpoints: _containers.RepeatedCompositeFieldContainer[Endpoint]
    encryption_mode: EncryptionMode
    keys: _containers.RepeatedCompositeFieldContainer[MediaKey]
    def __init__(self, endpoints: _Optional[_Iterable[_Union[Endpoint, _Mapping]]] = ..., encryption_mode: _Optional[_Union[EncryptionMode, str]] = ..., keys: _Optional[_Iterable[_Union[MediaKey, _Mapping]]] = ...) -> None: ...

class Endpoint(_message.Message):
    __slots__ = ("url", "credentials", "purpose")
    URL_FIELD_NUMBER: _ClassVar[int]
    CREDENTIALS_FIELD_NUMBER: _ClassVar[int]
    PURPOSE_FIELD_NUMBER: _ClassVar[int]
    url: str
    credentials: str
    purpose: EndpointPurpose
    def __init__(self, url: _Optional[str] = ..., credentials: _Optional[str] = ..., purpose: _Optional[_Union[EndpointPurpose, str]] = ...) -> None: ...

class MediaKey(_message.Message):
    __slots__ = ("participant_identity", "index", "key")
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    INDEX_FIELD_NUMBER: _ClassVar[int]
    KEY_FIELD_NUMBER: _ClassVar[int]
    participant_identity: str
    index: int
    key: bytes
    def __init__(self, participant_identity: _Optional[str] = ..., index: _Optional[int] = ..., key: _Optional[bytes] = ...) -> None: ...
