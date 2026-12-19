from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class HealthComponent(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    HEALTH_COMPONENT_UNSPECIFIED: _ClassVar[HealthComponent]
    HEALTH_COMPONENT_LOCAL_INFERENCE: _ClassVar[HealthComponent]
    HEALTH_COMPONENT_MATRIX: _ClassVar[HealthComponent]

class HealthState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    HEALTH_STATE_UNSPECIFIED: _ClassVar[HealthState]
    HEALTH_STATE_HEALTHY: _ClassVar[HealthState]
    HEALTH_STATE_DEGRADED: _ClassVar[HealthState]
    HEALTH_STATE_FAILING: _ClassVar[HealthState]

class MediaKeyRejectedReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MEDIA_KEY_REJECTED_REASON_UNSPECIFIED: _ClassVar[MediaKeyRejectedReason]
    MEDIA_KEY_REJECTED_REASON_NOT_ENCRYPTED: _ClassVar[MediaKeyRejectedReason]
    MEDIA_KEY_REJECTED_REASON_DEVICE_MISMATCH: _ClassVar[MediaKeyRejectedReason]
    MEDIA_KEY_REJECTED_REASON_UNTRUSTED: _ClassVar[MediaKeyRejectedReason]

class SessionStateKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SESSION_STATE_KIND_UNSPECIFIED: _ClassVar[SessionStateKind]
    SESSION_STATE_KIND_ACTIVE: _ClassVar[SessionStateKind]
    SESSION_STATE_KIND_SUSPENDED: _ClassVar[SessionStateKind]
    SESSION_STATE_KIND_ENDING: _ClassVar[SessionStateKind]
    SESSION_STATE_KIND_LISTENING_ONLY: _ClassVar[SessionStateKind]

class SessionStateReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SESSION_STATE_REASON_UNSPECIFIED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_MULTIPARTY: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_ONE_TO_ONE: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_MULTIPARTY_TIMEOUT: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_TTS_EXHAUSTED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_ASR_EXHAUSTED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_ASR_EXHAUSTED_TIMEOUT: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_CALL_ENDED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_RING_TIMEOUT: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_MEMBERSHIP_EXPIRED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_DETACHED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_AGENT_HANGUP: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_CALL_DECLINED: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_SHUTDOWN: _ClassVar[SessionStateReason]
    SESSION_STATE_REASON_MEDIA_LOST: _ClassVar[SessionStateReason]

class ReactionOutcome(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    REACTION_OUTCOME_UNSPECIFIED: _ClassVar[ReactionOutcome]
    REACTION_OUTCOME_PLAYED: _ClassVar[ReactionOutcome]
    REACTION_OUTCOME_TTL: _ClassVar[ReactionOutcome]
    REACTION_OUTCOME_COOLDOWN: _ClassVar[ReactionOutcome]
    REACTION_OUTCOME_UNAVAILABLE: _ClassVar[ReactionOutcome]

class ResponsePriority(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RESPONSE_PRIORITY_UNSPECIFIED: _ClassVar[ResponsePriority]
    RESPONSE_PRIORITY_NORMAL: _ClassVar[ResponsePriority]
    RESPONSE_PRIORITY_NOTIFICATION: _ClassVar[ResponsePriority]
    RESPONSE_PRIORITY_BACKGROUND: _ClassVar[ResponsePriority]

class ExpressionKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EXPRESSION_KIND_UNSPECIFIED: _ClassVar[ExpressionKind]
    EXPRESSION_KIND_NONVERBAL: _ClassVar[ExpressionKind]
    EXPRESSION_KIND_EMOTION: _ClassVar[ExpressionKind]
    EXPRESSION_KIND_STYLE: _ClassVar[ExpressionKind]
    EXPRESSION_KIND_PAUSE: _ClassVar[ExpressionKind]

class ResponseStateKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RESPONSE_STATE_KIND_UNSPECIFIED: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_PENDING: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_SPEAKING: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_PAUSED: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_COMPLETED: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_CANCELLED: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_EXPIRED: _ClassVar[ResponseStateKind]
    RESPONSE_STATE_KIND_INTERRUPTED: _ClassVar[ResponseStateKind]

class ResponseEndReason(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RESPONSE_END_REASON_UNSPECIFIED: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_SUPERSEDED: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_TTL: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_AGENT_CANCEL: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_INTERRUPTED: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_HANGUP: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_FAILED: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_DRAFT_MISMATCH: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_PAUSE_CAP: _ClassVar[ResponseEndReason]
    RESPONSE_END_REASON_AGENT_DISCONNECTED: _ClassVar[ResponseEndReason]

class HeardConfidence(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    HEARD_CONFIDENCE_UNSPECIFIED: _ClassVar[HeardConfidence]
    HEARD_CONFIDENCE_COMPLETE: _ClassVar[HeardConfidence]
    HEARD_CONFIDENCE_TIMESTAMPED: _ClassVar[HeardConfidence]
    HEARD_CONFIDENCE_INTERPOLATED: _ClassVar[HeardConfidence]

class ProsodyFeatureKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PROSODY_FEATURE_KIND_UNSPECIFIED: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_PITCH_MEAN: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_PITCH_SD: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_ENERGY_MEAN: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_ENERGY_SD: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_RATE: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_PAUSE_RATIO: _ClassVar[ProsodyFeatureKind]
    PROSODY_FEATURE_KIND_PAUSE_MEAN: _ClassVar[ProsodyFeatureKind]

class SessionErrorCode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SESSION_ERROR_CODE_UNSPECIFIED: _ClassVar[SessionErrorCode]
    SESSION_ERROR_CODE_PENDING_LIMIT: _ClassVar[SessionErrorCode]
    SESSION_ERROR_CODE_TEXT_LIMIT: _ClassVar[SessionErrorCode]
    SESSION_ERROR_CODE_SESSION_UNKNOWN: _ClassVar[SessionErrorCode]
    SESSION_ERROR_CODE_RESUME_REJECTED: _ClassVar[SessionErrorCode]

class ProviderKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PROVIDER_KIND_UNSPECIFIED: _ClassVar[ProviderKind]
    PROVIDER_KIND_ASR: _ClassVar[ProviderKind]
    PROVIDER_KIND_TTS: _ClassVar[ProviderKind]

class ProviderErrorClass(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PROVIDER_ERROR_CLASS_UNSPECIFIED: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_TRANSIENT: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_RATE_LIMITED: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_REJECTED: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_PROTOCOL: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_TIMEOUT: _ClassVar[ProviderErrorClass]
    PROVIDER_ERROR_CLASS_EXHAUSTED: _ClassVar[ProviderErrorClass]

class ProviderHealthState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PROVIDER_HEALTH_STATE_UNSPECIFIED: _ClassVar[ProviderHealthState]
    PROVIDER_HEALTH_STATE_HEALTHY: _ClassVar[ProviderHealthState]
    PROVIDER_HEALTH_STATE_EXHAUSTED: _ClassVar[ProviderHealthState]

class CallDialOutcome(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CALL_DIAL_OUTCOME_UNSPECIFIED: _ClassVar[CallDialOutcome]
    CALL_DIAL_OUTCOME_RINGING: _ClassVar[CallDialOutcome]
    CALL_DIAL_OUTCOME_REFUSED: _ClassVar[CallDialOutcome]
    CALL_DIAL_OUTCOME_ALREADY_IN_CALL: _ClassVar[CallDialOutcome]
    CALL_DIAL_OUTCOME_ERROR: _ClassVar[CallDialOutcome]

class BudgetScope(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    BUDGET_SCOPE_UNSPECIFIED: _ClassVar[BudgetScope]
    BUDGET_SCOPE_SESSION: _ClassVar[BudgetScope]
    BUDGET_SCOPE_DAY: _ClassVar[BudgetScope]

class BudgetUnit(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    BUDGET_UNIT_UNSPECIFIED: _ClassVar[BudgetUnit]
    BUDGET_UNIT_AUDIO_MS: _ClassVar[BudgetUnit]
    BUDGET_UNIT_CHARACTERS: _ClassVar[BudgetUnit]
    BUDGET_UNIT_COST: _ClassVar[BudgetUnit]
    BUDGET_UNIT_TOKENS: _ClassVar[BudgetUnit]
    BUDGET_UNIT_DRAFTS: _ClassVar[BudgetUnit]
    BUDGET_UNIT_DISCARDED_DRAFTS: _ClassVar[BudgetUnit]
HEALTH_COMPONENT_UNSPECIFIED: HealthComponent
HEALTH_COMPONENT_LOCAL_INFERENCE: HealthComponent
HEALTH_COMPONENT_MATRIX: HealthComponent
HEALTH_STATE_UNSPECIFIED: HealthState
HEALTH_STATE_HEALTHY: HealthState
HEALTH_STATE_DEGRADED: HealthState
HEALTH_STATE_FAILING: HealthState
MEDIA_KEY_REJECTED_REASON_UNSPECIFIED: MediaKeyRejectedReason
MEDIA_KEY_REJECTED_REASON_NOT_ENCRYPTED: MediaKeyRejectedReason
MEDIA_KEY_REJECTED_REASON_DEVICE_MISMATCH: MediaKeyRejectedReason
MEDIA_KEY_REJECTED_REASON_UNTRUSTED: MediaKeyRejectedReason
SESSION_STATE_KIND_UNSPECIFIED: SessionStateKind
SESSION_STATE_KIND_ACTIVE: SessionStateKind
SESSION_STATE_KIND_SUSPENDED: SessionStateKind
SESSION_STATE_KIND_ENDING: SessionStateKind
SESSION_STATE_KIND_LISTENING_ONLY: SessionStateKind
SESSION_STATE_REASON_UNSPECIFIED: SessionStateReason
SESSION_STATE_REASON_MULTIPARTY: SessionStateReason
SESSION_STATE_REASON_ONE_TO_ONE: SessionStateReason
SESSION_STATE_REASON_MULTIPARTY_TIMEOUT: SessionStateReason
SESSION_STATE_REASON_TTS_EXHAUSTED: SessionStateReason
SESSION_STATE_REASON_ASR_EXHAUSTED: SessionStateReason
SESSION_STATE_REASON_ASR_EXHAUSTED_TIMEOUT: SessionStateReason
SESSION_STATE_REASON_CALL_ENDED: SessionStateReason
SESSION_STATE_REASON_RING_TIMEOUT: SessionStateReason
SESSION_STATE_REASON_MEMBERSHIP_EXPIRED: SessionStateReason
SESSION_STATE_REASON_DETACHED: SessionStateReason
SESSION_STATE_REASON_AGENT_HANGUP: SessionStateReason
SESSION_STATE_REASON_CALL_DECLINED: SessionStateReason
SESSION_STATE_REASON_SHUTDOWN: SessionStateReason
SESSION_STATE_REASON_MEDIA_LOST: SessionStateReason
REACTION_OUTCOME_UNSPECIFIED: ReactionOutcome
REACTION_OUTCOME_PLAYED: ReactionOutcome
REACTION_OUTCOME_TTL: ReactionOutcome
REACTION_OUTCOME_COOLDOWN: ReactionOutcome
REACTION_OUTCOME_UNAVAILABLE: ReactionOutcome
RESPONSE_PRIORITY_UNSPECIFIED: ResponsePriority
RESPONSE_PRIORITY_NORMAL: ResponsePriority
RESPONSE_PRIORITY_NOTIFICATION: ResponsePriority
RESPONSE_PRIORITY_BACKGROUND: ResponsePriority
EXPRESSION_KIND_UNSPECIFIED: ExpressionKind
EXPRESSION_KIND_NONVERBAL: ExpressionKind
EXPRESSION_KIND_EMOTION: ExpressionKind
EXPRESSION_KIND_STYLE: ExpressionKind
EXPRESSION_KIND_PAUSE: ExpressionKind
RESPONSE_STATE_KIND_UNSPECIFIED: ResponseStateKind
RESPONSE_STATE_KIND_PENDING: ResponseStateKind
RESPONSE_STATE_KIND_SPEAKING: ResponseStateKind
RESPONSE_STATE_KIND_PAUSED: ResponseStateKind
RESPONSE_STATE_KIND_COMPLETED: ResponseStateKind
RESPONSE_STATE_KIND_CANCELLED: ResponseStateKind
RESPONSE_STATE_KIND_EXPIRED: ResponseStateKind
RESPONSE_STATE_KIND_INTERRUPTED: ResponseStateKind
RESPONSE_END_REASON_UNSPECIFIED: ResponseEndReason
RESPONSE_END_REASON_SUPERSEDED: ResponseEndReason
RESPONSE_END_REASON_TTL: ResponseEndReason
RESPONSE_END_REASON_AGENT_CANCEL: ResponseEndReason
RESPONSE_END_REASON_INTERRUPTED: ResponseEndReason
RESPONSE_END_REASON_HANGUP: ResponseEndReason
RESPONSE_END_REASON_FAILED: ResponseEndReason
RESPONSE_END_REASON_DRAFT_MISMATCH: ResponseEndReason
RESPONSE_END_REASON_PAUSE_CAP: ResponseEndReason
RESPONSE_END_REASON_AGENT_DISCONNECTED: ResponseEndReason
HEARD_CONFIDENCE_UNSPECIFIED: HeardConfidence
HEARD_CONFIDENCE_COMPLETE: HeardConfidence
HEARD_CONFIDENCE_TIMESTAMPED: HeardConfidence
HEARD_CONFIDENCE_INTERPOLATED: HeardConfidence
PROSODY_FEATURE_KIND_UNSPECIFIED: ProsodyFeatureKind
PROSODY_FEATURE_KIND_PITCH_MEAN: ProsodyFeatureKind
PROSODY_FEATURE_KIND_PITCH_SD: ProsodyFeatureKind
PROSODY_FEATURE_KIND_ENERGY_MEAN: ProsodyFeatureKind
PROSODY_FEATURE_KIND_ENERGY_SD: ProsodyFeatureKind
PROSODY_FEATURE_KIND_RATE: ProsodyFeatureKind
PROSODY_FEATURE_KIND_PAUSE_RATIO: ProsodyFeatureKind
PROSODY_FEATURE_KIND_PAUSE_MEAN: ProsodyFeatureKind
SESSION_ERROR_CODE_UNSPECIFIED: SessionErrorCode
SESSION_ERROR_CODE_PENDING_LIMIT: SessionErrorCode
SESSION_ERROR_CODE_TEXT_LIMIT: SessionErrorCode
SESSION_ERROR_CODE_SESSION_UNKNOWN: SessionErrorCode
SESSION_ERROR_CODE_RESUME_REJECTED: SessionErrorCode
PROVIDER_KIND_UNSPECIFIED: ProviderKind
PROVIDER_KIND_ASR: ProviderKind
PROVIDER_KIND_TTS: ProviderKind
PROVIDER_ERROR_CLASS_UNSPECIFIED: ProviderErrorClass
PROVIDER_ERROR_CLASS_TRANSIENT: ProviderErrorClass
PROVIDER_ERROR_CLASS_RATE_LIMITED: ProviderErrorClass
PROVIDER_ERROR_CLASS_REJECTED: ProviderErrorClass
PROVIDER_ERROR_CLASS_PROTOCOL: ProviderErrorClass
PROVIDER_ERROR_CLASS_TIMEOUT: ProviderErrorClass
PROVIDER_ERROR_CLASS_EXHAUSTED: ProviderErrorClass
PROVIDER_HEALTH_STATE_UNSPECIFIED: ProviderHealthState
PROVIDER_HEALTH_STATE_HEALTHY: ProviderHealthState
PROVIDER_HEALTH_STATE_EXHAUSTED: ProviderHealthState
CALL_DIAL_OUTCOME_UNSPECIFIED: CallDialOutcome
CALL_DIAL_OUTCOME_RINGING: CallDialOutcome
CALL_DIAL_OUTCOME_REFUSED: CallDialOutcome
CALL_DIAL_OUTCOME_ALREADY_IN_CALL: CallDialOutcome
CALL_DIAL_OUTCOME_ERROR: CallDialOutcome
BUDGET_SCOPE_UNSPECIFIED: BudgetScope
BUDGET_SCOPE_SESSION: BudgetScope
BUDGET_SCOPE_DAY: BudgetScope
BUDGET_UNIT_UNSPECIFIED: BudgetUnit
BUDGET_UNIT_AUDIO_MS: BudgetUnit
BUDGET_UNIT_CHARACTERS: BudgetUnit
BUDGET_UNIT_COST: BudgetUnit
BUDGET_UNIT_TOKENS: BudgetUnit
BUDGET_UNIT_DRAFTS: BudgetUnit
BUDGET_UNIT_DISCARDED_DRAFTS: BudgetUnit

class AgentMessage(_message.Message):
    __slots__ = ("session_id", "hello", "response_start", "response_delta", "response_done", "response_cancel", "call_accept", "call_reject", "session_hangup", "turn_hold", "turn_release", "session_set_language", "playback_pause", "playback_resume", "playback_stop", "reaction_request", "reaction_policy", "usage_report", "call_dial")
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    HELLO_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_START_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_DELTA_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_DONE_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_CANCEL_FIELD_NUMBER: _ClassVar[int]
    CALL_ACCEPT_FIELD_NUMBER: _ClassVar[int]
    CALL_REJECT_FIELD_NUMBER: _ClassVar[int]
    SESSION_HANGUP_FIELD_NUMBER: _ClassVar[int]
    TURN_HOLD_FIELD_NUMBER: _ClassVar[int]
    TURN_RELEASE_FIELD_NUMBER: _ClassVar[int]
    SESSION_SET_LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_PAUSE_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_RESUME_FIELD_NUMBER: _ClassVar[int]
    PLAYBACK_STOP_FIELD_NUMBER: _ClassVar[int]
    REACTION_REQUEST_FIELD_NUMBER: _ClassVar[int]
    REACTION_POLICY_FIELD_NUMBER: _ClassVar[int]
    USAGE_REPORT_FIELD_NUMBER: _ClassVar[int]
    CALL_DIAL_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    hello: Hello
    response_start: ResponseStart
    response_delta: ResponseDelta
    response_done: ResponseDone
    response_cancel: ResponseCancel
    call_accept: CallAccept
    call_reject: CallReject
    session_hangup: SessionHangup
    turn_hold: TurnHold
    turn_release: TurnRelease
    session_set_language: SessionSetLanguage
    playback_pause: PlaybackPause
    playback_resume: PlaybackResume
    playback_stop: PlaybackStop
    reaction_request: ReactionRequest
    reaction_policy: ReactionPolicy
    usage_report: UsageReport
    call_dial: CallDial
    def __init__(self, session_id: _Optional[str] = ..., hello: _Optional[_Union[Hello, _Mapping]] = ..., response_start: _Optional[_Union[ResponseStart, _Mapping]] = ..., response_delta: _Optional[_Union[ResponseDelta, _Mapping]] = ..., response_done: _Optional[_Union[ResponseDone, _Mapping]] = ..., response_cancel: _Optional[_Union[ResponseCancel, _Mapping]] = ..., call_accept: _Optional[_Union[CallAccept, _Mapping]] = ..., call_reject: _Optional[_Union[CallReject, _Mapping]] = ..., session_hangup: _Optional[_Union[SessionHangup, _Mapping]] = ..., turn_hold: _Optional[_Union[TurnHold, _Mapping]] = ..., turn_release: _Optional[_Union[TurnRelease, _Mapping]] = ..., session_set_language: _Optional[_Union[SessionSetLanguage, _Mapping]] = ..., playback_pause: _Optional[_Union[PlaybackPause, _Mapping]] = ..., playback_resume: _Optional[_Union[PlaybackResume, _Mapping]] = ..., playback_stop: _Optional[_Union[PlaybackStop, _Mapping]] = ..., reaction_request: _Optional[_Union[ReactionRequest, _Mapping]] = ..., reaction_policy: _Optional[_Union[ReactionPolicy, _Mapping]] = ..., usage_report: _Optional[_Union[UsageReport, _Mapping]] = ..., call_dial: _Optional[_Union[CallDial, _Mapping]] = ...) -> None: ...

class EngineMessage(_message.Message):
    __slots__ = ("session_id", "seq", "hello_ack", "session_started", "turn_transcript", "response_state", "delivery_report", "session_error", "turn_started", "turn_reopened", "acoustic_observation", "session_state", "participant_joined", "participant_left", "reaction_result", "provider_error", "provider_health", "call_ring", "usage_summary", "media_key_rejected", "call_dial_result", "turn_draft", "engine_health")
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    SEQ_FIELD_NUMBER: _ClassVar[int]
    HELLO_ACK_FIELD_NUMBER: _ClassVar[int]
    SESSION_STARTED_FIELD_NUMBER: _ClassVar[int]
    TURN_TRANSCRIPT_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_STATE_FIELD_NUMBER: _ClassVar[int]
    DELIVERY_REPORT_FIELD_NUMBER: _ClassVar[int]
    SESSION_ERROR_FIELD_NUMBER: _ClassVar[int]
    TURN_STARTED_FIELD_NUMBER: _ClassVar[int]
    TURN_REOPENED_FIELD_NUMBER: _ClassVar[int]
    ACOUSTIC_OBSERVATION_FIELD_NUMBER: _ClassVar[int]
    SESSION_STATE_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANT_JOINED_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANT_LEFT_FIELD_NUMBER: _ClassVar[int]
    REACTION_RESULT_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_ERROR_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_HEALTH_FIELD_NUMBER: _ClassVar[int]
    CALL_RING_FIELD_NUMBER: _ClassVar[int]
    USAGE_SUMMARY_FIELD_NUMBER: _ClassVar[int]
    MEDIA_KEY_REJECTED_FIELD_NUMBER: _ClassVar[int]
    CALL_DIAL_RESULT_FIELD_NUMBER: _ClassVar[int]
    TURN_DRAFT_FIELD_NUMBER: _ClassVar[int]
    ENGINE_HEALTH_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    seq: int
    hello_ack: HelloAck
    session_started: SessionStarted
    turn_transcript: TurnTranscript
    response_state: ResponseState
    delivery_report: DeliveryReport
    session_error: SessionError
    turn_started: TurnStarted
    turn_reopened: TurnReopened
    acoustic_observation: AcousticObservation
    session_state: SessionState
    participant_joined: ParticipantJoined
    participant_left: ParticipantLeft
    reaction_result: ReactionResult
    provider_error: ProviderError
    provider_health: ProviderHealth
    call_ring: CallRing
    usage_summary: UsageSummary
    media_key_rejected: MediaKeyRejected
    call_dial_result: CallDialResult
    turn_draft: TurnDraft
    engine_health: EngineHealth
    def __init__(self, session_id: _Optional[str] = ..., seq: _Optional[int] = ..., hello_ack: _Optional[_Union[HelloAck, _Mapping]] = ..., session_started: _Optional[_Union[SessionStarted, _Mapping]] = ..., turn_transcript: _Optional[_Union[TurnTranscript, _Mapping]] = ..., response_state: _Optional[_Union[ResponseState, _Mapping]] = ..., delivery_report: _Optional[_Union[DeliveryReport, _Mapping]] = ..., session_error: _Optional[_Union[SessionError, _Mapping]] = ..., turn_started: _Optional[_Union[TurnStarted, _Mapping]] = ..., turn_reopened: _Optional[_Union[TurnReopened, _Mapping]] = ..., acoustic_observation: _Optional[_Union[AcousticObservation, _Mapping]] = ..., session_state: _Optional[_Union[SessionState, _Mapping]] = ..., participant_joined: _Optional[_Union[ParticipantJoined, _Mapping]] = ..., participant_left: _Optional[_Union[ParticipantLeft, _Mapping]] = ..., reaction_result: _Optional[_Union[ReactionResult, _Mapping]] = ..., provider_error: _Optional[_Union[ProviderError, _Mapping]] = ..., provider_health: _Optional[_Union[ProviderHealth, _Mapping]] = ..., call_ring: _Optional[_Union[CallRing, _Mapping]] = ..., usage_summary: _Optional[_Union[UsageSummary, _Mapping]] = ..., media_key_rejected: _Optional[_Union[MediaKeyRejected, _Mapping]] = ..., call_dial_result: _Optional[_Union[CallDialResult, _Mapping]] = ..., turn_draft: _Optional[_Union[TurnDraft, _Mapping]] = ..., engine_health: _Optional[_Union[EngineHealth, _Mapping]] = ...) -> None: ...

class EngineHealth(_message.Message):
    __slots__ = ("component", "state", "detail")
    COMPONENT_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    DETAIL_FIELD_NUMBER: _ClassVar[int]
    component: HealthComponent
    state: HealthState
    detail: str
    def __init__(self, component: _Optional[_Union[HealthComponent, str]] = ..., state: _Optional[_Union[HealthState, str]] = ..., detail: _Optional[str] = ...) -> None: ...

class MediaKeyRejected(_message.Message):
    __slots__ = ("participant", "device", "reason")
    PARTICIPANT_FIELD_NUMBER: _ClassVar[int]
    DEVICE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    participant: str
    device: str
    reason: MediaKeyRejectedReason
    def __init__(self, participant: _Optional[str] = ..., device: _Optional[str] = ..., reason: _Optional[_Union[MediaKeyRejectedReason, str]] = ...) -> None: ...

class Hello(_message.Message):
    __slots__ = ("features", "client_name", "client_version", "resume")
    FEATURES_FIELD_NUMBER: _ClassVar[int]
    CLIENT_NAME_FIELD_NUMBER: _ClassVar[int]
    CLIENT_VERSION_FIELD_NUMBER: _ClassVar[int]
    RESUME_FIELD_NUMBER: _ClassVar[int]
    features: _containers.RepeatedScalarFieldContainer[str]
    client_name: str
    client_version: str
    resume: _containers.RepeatedCompositeFieldContainer[SessionResume]
    def __init__(self, features: _Optional[_Iterable[str]] = ..., client_name: _Optional[str] = ..., client_version: _Optional[str] = ..., resume: _Optional[_Iterable[_Union[SessionResume, _Mapping]]] = ...) -> None: ...

class SessionResume(_message.Message):
    __slots__ = ("session_id", "last_seq")
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    LAST_SEQ_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    last_seq: int
    def __init__(self, session_id: _Optional[str] = ..., last_seq: _Optional[int] = ...) -> None: ...

class HelloAck(_message.Message):
    __slots__ = ("features", "server_version")
    FEATURES_FIELD_NUMBER: _ClassVar[int]
    SERVER_VERSION_FIELD_NUMBER: _ClassVar[int]
    features: _containers.RepeatedScalarFieldContainer[str]
    server_version: str
    def __init__(self, features: _Optional[_Iterable[str]] = ..., server_version: _Optional[str] = ...) -> None: ...

class SessionStarted(_message.Message):
    __slots__ = ("capabilities", "participants", "language", "metadata")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    CAPABILITIES_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANTS_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    capabilities: SessionCapabilities
    participants: _containers.RepeatedScalarFieldContainer[str]
    language: str
    metadata: _containers.ScalarMap[str, str]
    def __init__(self, capabilities: _Optional[_Union[SessionCapabilities, _Mapping]] = ..., participants: _Optional[_Iterable[str]] = ..., language: _Optional[str] = ..., metadata: _Optional[_Mapping[str, str]] = ...) -> None: ...

class CallRing(_message.Message):
    __slots__ = ("metadata", "caller", "timeout_ms")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    METADATA_FIELD_NUMBER: _ClassVar[int]
    CALLER_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_MS_FIELD_NUMBER: _ClassVar[int]
    metadata: _containers.ScalarMap[str, str]
    caller: str
    timeout_ms: int
    def __init__(self, metadata: _Optional[_Mapping[str, str]] = ..., caller: _Optional[str] = ..., timeout_ms: _Optional[int] = ...) -> None: ...

class SessionCapabilities(_message.Message):
    __slots__ = ("emotion_inference", "acoustic_observation", "reaction_kinds", "local_inference", "speculation")
    EMOTION_INFERENCE_FIELD_NUMBER: _ClassVar[int]
    ACOUSTIC_OBSERVATION_FIELD_NUMBER: _ClassVar[int]
    REACTION_KINDS_FIELD_NUMBER: _ClassVar[int]
    LOCAL_INFERENCE_FIELD_NUMBER: _ClassVar[int]
    SPECULATION_FIELD_NUMBER: _ClassVar[int]
    emotion_inference: bool
    acoustic_observation: bool
    reaction_kinds: _containers.RepeatedScalarFieldContainer[str]
    local_inference: LocalInference
    speculation: bool
    def __init__(self, emotion_inference: bool = ..., acoustic_observation: bool = ..., reaction_kinds: _Optional[_Iterable[str]] = ..., local_inference: _Optional[_Union[LocalInference, _Mapping]] = ..., speculation: bool = ...) -> None: ...

class LocalInference(_message.Message):
    __slots__ = ("vad", "turn_detection", "degraded")
    VAD_FIELD_NUMBER: _ClassVar[int]
    TURN_DETECTION_FIELD_NUMBER: _ClassVar[int]
    DEGRADED_FIELD_NUMBER: _ClassVar[int]
    vad: str
    turn_detection: bool
    degraded: bool
    def __init__(self, vad: _Optional[str] = ..., turn_detection: bool = ..., degraded: bool = ...) -> None: ...

class SessionState(_message.Message):
    __slots__ = ("state", "reason")
    STATE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    state: SessionStateKind
    reason: SessionStateReason
    def __init__(self, state: _Optional[_Union[SessionStateKind, str]] = ..., reason: _Optional[_Union[SessionStateReason, str]] = ...) -> None: ...

class ParticipantJoined(_message.Message):
    __slots__ = ("participant_identity",)
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    participant_identity: str
    def __init__(self, participant_identity: _Optional[str] = ...) -> None: ...

class ParticipantLeft(_message.Message):
    __slots__ = ("participant_identity",)
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    participant_identity: str
    def __init__(self, participant_identity: _Optional[str] = ...) -> None: ...

class ReactionRequest(_message.Message):
    __slots__ = ("reaction_id", "kind", "intensity", "ttl_ms")
    REACTION_ID_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    INTENSITY_FIELD_NUMBER: _ClassVar[int]
    TTL_MS_FIELD_NUMBER: _ClassVar[int]
    reaction_id: str
    kind: str
    intensity: float
    ttl_ms: int
    def __init__(self, reaction_id: _Optional[str] = ..., kind: _Optional[str] = ..., intensity: _Optional[float] = ..., ttl_ms: _Optional[int] = ...) -> None: ...

class ReactionPolicy(_message.Message):
    __slots__ = ("backchannel_kinds", "intensity")
    BACKCHANNEL_KINDS_FIELD_NUMBER: _ClassVar[int]
    INTENSITY_FIELD_NUMBER: _ClassVar[int]
    backchannel_kinds: _containers.RepeatedScalarFieldContainer[str]
    intensity: float
    def __init__(self, backchannel_kinds: _Optional[_Iterable[str]] = ..., intensity: _Optional[float] = ...) -> None: ...

class ReactionResult(_message.Message):
    __slots__ = ("reaction_id", "outcome")
    REACTION_ID_FIELD_NUMBER: _ClassVar[int]
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    reaction_id: str
    outcome: ReactionOutcome
    def __init__(self, reaction_id: _Optional[str] = ..., outcome: _Optional[_Union[ReactionOutcome, str]] = ...) -> None: ...

class TurnTranscript(_message.Message):
    __slots__ = ("turn_id", "revision", "text", "committed", "participant_identity", "gap", "confirmed_draft_revision")
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    COMMITTED_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    GAP_FIELD_NUMBER: _ClassVar[int]
    CONFIRMED_DRAFT_REVISION_FIELD_NUMBER: _ClassVar[int]
    turn_id: str
    revision: int
    text: str
    committed: bool
    participant_identity: str
    gap: bool
    confirmed_draft_revision: int
    def __init__(self, turn_id: _Optional[str] = ..., revision: _Optional[int] = ..., text: _Optional[str] = ..., committed: bool = ..., participant_identity: _Optional[str] = ..., gap: bool = ..., confirmed_draft_revision: _Optional[int] = ...) -> None: ...

class TurnDraft(_message.Message):
    __slots__ = ("turn_id", "revision", "text", "participant_identity")
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    turn_id: str
    revision: int
    text: str
    participant_identity: str
    def __init__(self, turn_id: _Optional[str] = ..., revision: _Optional[int] = ..., text: _Optional[str] = ..., participant_identity: _Optional[str] = ...) -> None: ...

class TurnStarted(_message.Message):
    __slots__ = ("turn_id", "participant_identity")
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    PARTICIPANT_IDENTITY_FIELD_NUMBER: _ClassVar[int]
    turn_id: str
    participant_identity: str
    def __init__(self, turn_id: _Optional[str] = ..., participant_identity: _Optional[str] = ...) -> None: ...

class TurnReopened(_message.Message):
    __slots__ = ("turn_id", "revision")
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    turn_id: str
    revision: int
    def __init__(self, turn_id: _Optional[str] = ..., revision: _Optional[int] = ...) -> None: ...

class TurnHold(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class TurnRelease(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SessionSetLanguage(_message.Message):
    __slots__ = ("language",)
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    language: str
    def __init__(self, language: _Optional[str] = ...) -> None: ...

class ResponseStart(_message.Message):
    __slots__ = ("response_id", "turn_id", "priority", "ttl_ms", "filler", "draft_revision")
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    TTL_MS_FIELD_NUMBER: _ClassVar[int]
    FILLER_FIELD_NUMBER: _ClassVar[int]
    DRAFT_REVISION_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    turn_id: str
    priority: ResponsePriority
    ttl_ms: int
    filler: bool
    draft_revision: int
    def __init__(self, response_id: _Optional[str] = ..., turn_id: _Optional[str] = ..., priority: _Optional[_Union[ResponsePriority, str]] = ..., ttl_ms: _Optional[int] = ..., filler: bool = ..., draft_revision: _Optional[int] = ...) -> None: ...

class ResponseDelta(_message.Message):
    __slots__ = ("response_id", "offset", "text", "expressions")
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    EXPRESSIONS_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    offset: int
    text: str
    expressions: _containers.RepeatedCompositeFieldContainer[Expression]
    def __init__(self, response_id: _Optional[str] = ..., offset: _Optional[int] = ..., text: _Optional[str] = ..., expressions: _Optional[_Iterable[_Union[Expression, _Mapping]]] = ...) -> None: ...

class Expression(_message.Message):
    __slots__ = ("kind", "value", "offset")
    KIND_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    kind: ExpressionKind
    value: str
    offset: int
    def __init__(self, kind: _Optional[_Union[ExpressionKind, str]] = ..., value: _Optional[str] = ..., offset: _Optional[int] = ...) -> None: ...

class ResponseDone(_message.Message):
    __slots__ = ("response_id",)
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    def __init__(self, response_id: _Optional[str] = ...) -> None: ...

class ResponseCancel(_message.Message):
    __slots__ = ("response_id",)
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    def __init__(self, response_id: _Optional[str] = ...) -> None: ...

class PlaybackPause(_message.Message):
    __slots__ = ("response_id",)
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    def __init__(self, response_id: _Optional[str] = ...) -> None: ...

class PlaybackResume(_message.Message):
    __slots__ = ("response_id",)
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    def __init__(self, response_id: _Optional[str] = ...) -> None: ...

class PlaybackStop(_message.Message):
    __slots__ = ("response_id",)
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    def __init__(self, response_id: _Optional[str] = ...) -> None: ...

class ResponseState(_message.Message):
    __slots__ = ("response_id", "state", "reason", "interrupting_turn_id")
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    INTERRUPTING_TURN_ID_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    state: ResponseStateKind
    reason: ResponseEndReason
    interrupting_turn_id: str
    def __init__(self, response_id: _Optional[str] = ..., state: _Optional[_Union[ResponseStateKind, str]] = ..., reason: _Optional[_Union[ResponseEndReason, str]] = ..., interrupting_turn_id: _Optional[str] = ...) -> None: ...

class DeliveryReport(_message.Message):
    __slots__ = ("response_id", "generated_offset", "submitted_offset", "synthesised_offset", "published_offset", "heard_offset", "heard_prefix", "unheard_remainder", "heard_ms", "confidence")
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    GENERATED_OFFSET_FIELD_NUMBER: _ClassVar[int]
    SUBMITTED_OFFSET_FIELD_NUMBER: _ClassVar[int]
    SYNTHESISED_OFFSET_FIELD_NUMBER: _ClassVar[int]
    PUBLISHED_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HEARD_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HEARD_PREFIX_FIELD_NUMBER: _ClassVar[int]
    UNHEARD_REMAINDER_FIELD_NUMBER: _ClassVar[int]
    HEARD_MS_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    generated_offset: int
    submitted_offset: int
    synthesised_offset: int
    published_offset: int
    heard_offset: int
    heard_prefix: str
    unheard_remainder: str
    heard_ms: int
    confidence: HeardConfidence
    def __init__(self, response_id: _Optional[str] = ..., generated_offset: _Optional[int] = ..., submitted_offset: _Optional[int] = ..., synthesised_offset: _Optional[int] = ..., published_offset: _Optional[int] = ..., heard_offset: _Optional[int] = ..., heard_prefix: _Optional[str] = ..., unheard_remainder: _Optional[str] = ..., heard_ms: _Optional[int] = ..., confidence: _Optional[_Union[HeardConfidence, str]] = ...) -> None: ...

class AcousticObservation(_message.Message):
    __slots__ = ("turn_id", "revision", "features", "baseline_turns", "speech_ms", "voiced_ms", "pause_count", "emotions", "emotion_model")
    TURN_ID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    FEATURES_FIELD_NUMBER: _ClassVar[int]
    BASELINE_TURNS_FIELD_NUMBER: _ClassVar[int]
    SPEECH_MS_FIELD_NUMBER: _ClassVar[int]
    VOICED_MS_FIELD_NUMBER: _ClassVar[int]
    PAUSE_COUNT_FIELD_NUMBER: _ClassVar[int]
    EMOTIONS_FIELD_NUMBER: _ClassVar[int]
    EMOTION_MODEL_FIELD_NUMBER: _ClassVar[int]
    turn_id: str
    revision: int
    features: _containers.RepeatedCompositeFieldContainer[ProsodyFeature]
    baseline_turns: int
    speech_ms: int
    voiced_ms: int
    pause_count: int
    emotions: _containers.RepeatedCompositeFieldContainer[EmotionScore]
    emotion_model: str
    def __init__(self, turn_id: _Optional[str] = ..., revision: _Optional[int] = ..., features: _Optional[_Iterable[_Union[ProsodyFeature, _Mapping]]] = ..., baseline_turns: _Optional[int] = ..., speech_ms: _Optional[int] = ..., voiced_ms: _Optional[int] = ..., pause_count: _Optional[int] = ..., emotions: _Optional[_Iterable[_Union[EmotionScore, _Mapping]]] = ..., emotion_model: _Optional[str] = ...) -> None: ...

class EmotionScore(_message.Message):
    __slots__ = ("label", "score")
    LABEL_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    label: str
    score: float
    def __init__(self, label: _Optional[str] = ..., score: _Optional[float] = ...) -> None: ...

class ProsodyFeature(_message.Message):
    __slots__ = ("kind", "value", "z")
    KIND_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    Z_FIELD_NUMBER: _ClassVar[int]
    kind: ProsodyFeatureKind
    value: float
    z: float
    def __init__(self, kind: _Optional[_Union[ProsodyFeatureKind, str]] = ..., value: _Optional[float] = ..., z: _Optional[float] = ...) -> None: ...

class SessionError(_message.Message):
    __slots__ = ("code", "ref_id", "message")
    CODE_FIELD_NUMBER: _ClassVar[int]
    REF_ID_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    code: SessionErrorCode
    ref_id: str
    message: str
    def __init__(self, code: _Optional[_Union[SessionErrorCode, str]] = ..., ref_id: _Optional[str] = ..., message: _Optional[str] = ...) -> None: ...

class ProviderError(_message.Message):
    __slots__ = ("kind", "provider", "ref_id", "status", "code", "turn_dropped")
    KIND_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_FIELD_NUMBER: _ClassVar[int]
    CLASS_FIELD_NUMBER: _ClassVar[int]
    REF_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CODE_FIELD_NUMBER: _ClassVar[int]
    TURN_DROPPED_FIELD_NUMBER: _ClassVar[int]
    kind: ProviderKind
    provider: str
    ref_id: str
    status: int
    code: str
    turn_dropped: bool
    def __init__(self, kind: _Optional[_Union[ProviderKind, str]] = ..., provider: _Optional[str] = ..., ref_id: _Optional[str] = ..., status: _Optional[int] = ..., code: _Optional[str] = ..., turn_dropped: bool = ..., **kwargs) -> None: ...

class ProviderHealth(_message.Message):
    __slots__ = ("kind", "provider", "state", "cooldown_ms")
    KIND_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    COOLDOWN_MS_FIELD_NUMBER: _ClassVar[int]
    kind: ProviderKind
    provider: str
    state: ProviderHealthState
    cooldown_ms: int
    def __init__(self, kind: _Optional[_Union[ProviderKind, str]] = ..., provider: _Optional[str] = ..., state: _Optional[_Union[ProviderHealthState, str]] = ..., cooldown_ms: _Optional[int] = ...) -> None: ...

class CallAccept(_message.Message):
    __slots__ = ("language",)
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    language: str
    def __init__(self, language: _Optional[str] = ...) -> None: ...

class CallReject(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class CallDial(_message.Message):
    __slots__ = ("idempotency_key", "matrix_user", "matrix_room", "language")
    IDEMPOTENCY_KEY_FIELD_NUMBER: _ClassVar[int]
    MATRIX_USER_FIELD_NUMBER: _ClassVar[int]
    MATRIX_ROOM_FIELD_NUMBER: _ClassVar[int]
    LANGUAGE_FIELD_NUMBER: _ClassVar[int]
    idempotency_key: str
    matrix_user: str
    matrix_room: str
    language: str
    def __init__(self, idempotency_key: _Optional[str] = ..., matrix_user: _Optional[str] = ..., matrix_room: _Optional[str] = ..., language: _Optional[str] = ...) -> None: ...

class CallDialResult(_message.Message):
    __slots__ = ("idempotency_key", "outcome", "message")
    IDEMPOTENCY_KEY_FIELD_NUMBER: _ClassVar[int]
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    idempotency_key: str
    outcome: CallDialOutcome
    message: str
    def __init__(self, idempotency_key: _Optional[str] = ..., outcome: _Optional[_Union[CallDialOutcome, str]] = ..., message: _Optional[str] = ...) -> None: ...

class UsageReport(_message.Message):
    __slots__ = ("response_id", "model", "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")
    RESPONSE_ID_FIELD_NUMBER: _ClassVar[int]
    MODEL_FIELD_NUMBER: _ClassVar[int]
    INPUT_TOKENS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_TOKENS_FIELD_NUMBER: _ClassVar[int]
    CACHE_READ_TOKENS_FIELD_NUMBER: _ClassVar[int]
    CACHE_WRITE_TOKENS_FIELD_NUMBER: _ClassVar[int]
    response_id: str
    model: str
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int
    def __init__(self, response_id: _Optional[str] = ..., model: _Optional[str] = ..., input_tokens: _Optional[int] = ..., output_tokens: _Optional[int] = ..., cache_read_tokens: _Optional[int] = ..., cache_write_tokens: _Optional[int] = ...) -> None: ...

class UsageSummary(_message.Message):
    __slots__ = ("final", "elapsed_ms", "providers", "agent", "budgets", "estimated_cost", "speculation")
    FINAL_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_MS_FIELD_NUMBER: _ClassVar[int]
    PROVIDERS_FIELD_NUMBER: _ClassVar[int]
    AGENT_FIELD_NUMBER: _ClassVar[int]
    BUDGETS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_FIELD_NUMBER: _ClassVar[int]
    SPECULATION_FIELD_NUMBER: _ClassVar[int]
    final: bool
    elapsed_ms: int
    providers: _containers.RepeatedCompositeFieldContainer[ProviderUsage]
    agent: _containers.RepeatedCompositeFieldContainer[AgentUsage]
    budgets: _containers.RepeatedCompositeFieldContainer[UsageBudget]
    estimated_cost: CostEstimate
    speculation: SpeculationUsage
    def __init__(self, final: bool = ..., elapsed_ms: _Optional[int] = ..., providers: _Optional[_Iterable[_Union[ProviderUsage, _Mapping]]] = ..., agent: _Optional[_Iterable[_Union[AgentUsage, _Mapping]]] = ..., budgets: _Optional[_Iterable[_Union[UsageBudget, _Mapping]]] = ..., estimated_cost: _Optional[_Union[CostEstimate, _Mapping]] = ..., speculation: _Optional[_Union[SpeculationUsage, _Mapping]] = ...) -> None: ...

class SpeculationUsage(_message.Message):
    __slots__ = ("drafts_offered", "drafts_confirmed", "drafts_discarded")
    DRAFTS_OFFERED_FIELD_NUMBER: _ClassVar[int]
    DRAFTS_CONFIRMED_FIELD_NUMBER: _ClassVar[int]
    DRAFTS_DISCARDED_FIELD_NUMBER: _ClassVar[int]
    drafts_offered: int
    drafts_confirmed: int
    drafts_discarded: int
    def __init__(self, drafts_offered: _Optional[int] = ..., drafts_confirmed: _Optional[int] = ..., drafts_discarded: _Optional[int] = ...) -> None: ...

class ProviderUsage(_message.Message):
    __slots__ = ("kind", "provider", "requests", "retries", "errors", "audio_ms", "duplicate_audio_ms", "characters", "duplicate_characters", "synthesized_ms", "cancelled_requests", "discarded_audio_ms", "estimated_cost")
    KIND_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_FIELD_NUMBER: _ClassVar[int]
    REQUESTS_FIELD_NUMBER: _ClassVar[int]
    RETRIES_FIELD_NUMBER: _ClassVar[int]
    ERRORS_FIELD_NUMBER: _ClassVar[int]
    AUDIO_MS_FIELD_NUMBER: _ClassVar[int]
    DUPLICATE_AUDIO_MS_FIELD_NUMBER: _ClassVar[int]
    CHARACTERS_FIELD_NUMBER: _ClassVar[int]
    DUPLICATE_CHARACTERS_FIELD_NUMBER: _ClassVar[int]
    SYNTHESIZED_MS_FIELD_NUMBER: _ClassVar[int]
    CANCELLED_REQUESTS_FIELD_NUMBER: _ClassVar[int]
    DISCARDED_AUDIO_MS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_FIELD_NUMBER: _ClassVar[int]
    kind: ProviderKind
    provider: str
    requests: int
    retries: int
    errors: int
    audio_ms: int
    duplicate_audio_ms: int
    characters: int
    duplicate_characters: int
    synthesized_ms: int
    cancelled_requests: int
    discarded_audio_ms: int
    estimated_cost: CostEstimate
    def __init__(self, kind: _Optional[_Union[ProviderKind, str]] = ..., provider: _Optional[str] = ..., requests: _Optional[int] = ..., retries: _Optional[int] = ..., errors: _Optional[int] = ..., audio_ms: _Optional[int] = ..., duplicate_audio_ms: _Optional[int] = ..., characters: _Optional[int] = ..., duplicate_characters: _Optional[int] = ..., synthesized_ms: _Optional[int] = ..., cancelled_requests: _Optional[int] = ..., discarded_audio_ms: _Optional[int] = ..., estimated_cost: _Optional[_Union[CostEstimate, _Mapping]] = ...) -> None: ...

class AgentUsage(_message.Message):
    __slots__ = ("model", "reports", "input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "estimated_cost")
    MODEL_FIELD_NUMBER: _ClassVar[int]
    REPORTS_FIELD_NUMBER: _ClassVar[int]
    INPUT_TOKENS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_TOKENS_FIELD_NUMBER: _ClassVar[int]
    CACHE_READ_TOKENS_FIELD_NUMBER: _ClassVar[int]
    CACHE_WRITE_TOKENS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_FIELD_NUMBER: _ClassVar[int]
    model: str
    reports: int
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int
    estimated_cost: CostEstimate
    def __init__(self, model: _Optional[str] = ..., reports: _Optional[int] = ..., input_tokens: _Optional[int] = ..., output_tokens: _Optional[int] = ..., cache_read_tokens: _Optional[int] = ..., cache_write_tokens: _Optional[int] = ..., estimated_cost: _Optional[_Union[CostEstimate, _Mapping]] = ...) -> None: ...

class CostEstimate(_message.Message):
    __slots__ = ("currency", "amount")
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    currency: str
    amount: float
    def __init__(self, currency: _Optional[str] = ..., amount: _Optional[float] = ...) -> None: ...

class UsageBudget(_message.Message):
    __slots__ = ("scope", "kind", "provider", "unit", "limit", "used", "enforced", "exceeded")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    PROVIDER_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    USED_FIELD_NUMBER: _ClassVar[int]
    ENFORCED_FIELD_NUMBER: _ClassVar[int]
    EXCEEDED_FIELD_NUMBER: _ClassVar[int]
    scope: BudgetScope
    kind: ProviderKind
    provider: str
    unit: BudgetUnit
    limit: float
    used: float
    enforced: bool
    exceeded: bool
    def __init__(self, scope: _Optional[_Union[BudgetScope, str]] = ..., kind: _Optional[_Union[ProviderKind, str]] = ..., provider: _Optional[str] = ..., unit: _Optional[_Union[BudgetUnit, str]] = ..., limit: _Optional[float] = ..., used: _Optional[float] = ..., enforced: bool = ..., exceeded: bool = ...) -> None: ...

class SessionHangup(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...
