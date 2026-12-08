# GENERATED FROM openapi/galileo-v1.yaml -- DO NOT EDIT.
# Regenerate with `uv run python scripts/generate_models.py`.
# Value constraints are stripped on purpose; see that script.

from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated, Any, Dict, Literal


class ModelId(Enum):
    """
    The API model. `galileo2-pm` checks prompt alignment only. `galileo-pm`, its earlier name, is still accepted and runs the same model; responses always name it `galileo2-pm`. It requires a nonblank prompt, runs only `prompt_misalignment`, and refuses `visual_glitch` in `glitch_types` with `400 unsupported_glitch_type`. It has its own price (`PricingRates.per_second_per_run_by_model`). Omitting `model` means `galileo2-pm`.

    `galileo-1.0` (and `galileo`), which adds visual-glitch detection, is available only to accounts with Galileo access, and is deliberately not in this enum: for every other account it is refused with `400 model_not_available` before anything is charged. An account with Galileo access may send it anyway, and `GET /v1/models` lists it for that account. An omitted `model` means `galileo2-pm` for every account, with or without Galileo access.
    """

    galileo2_pm = 'galileo2-pm'
    galileo_pm = 'galileo-pm'


class EvaluationModelId(Enum):
    """
    The model an evaluation ran. `galileo2-pm` for every evaluation submitted with an API key since 2026-11-23 (including runs submitted as `galileo-pm`, its earlier name); `galileo` appears on evaluations created earlier, or in the console.
    """

    galileo = 'galileo'
    galileo2_pm = 'galileo2-pm'


class GlitchType(Enum):
    """
    `visual_glitch` is available only to accounts with Galileo access. For every other account it is refused in `glitch_types` with `400 unsupported_glitch_type`, and never appears in a response.
    """

    visual_glitch = 'visual_glitch'
    prompt_misalignment = 'prompt_misalignment'


class EvaluationStatus(Enum):
    pending_clip = 'pending_clip'
    queued = 'queued'
    processing = 'processing'
    completed = 'completed'
    partial = 'partial'
    failed = 'failed'


class DetectorStatus(Enum):
    pending = 'pending'
    completed = 'completed'
    failed = 'failed'
    skipped = 'skipped'


class VideoStatus(Enum):
    pending = 'pending'
    processing = 'processing'
    ready = 'ready'
    failed = 'failed'


class ContentType(Enum):
    """
    MP4, QuickTime (.mov) or WebM. The video inside must be H.264, H.265 (HEVC) or VP9.
    """

    video_mp4 = 'video/mp4'
    video_quicktime = 'video/quicktime'
    video_webm = 'video/webm'


class Container(Enum):
    """
    What the container really is, from its `ftyp` brand. Send it when you know: a QuickTime (`.mov`) file renamed to `.mp4` is named in the refusal it produces, which is otherwise very hard to act on.
    """

    mp4 = 'mp4'
    quicktime = 'quicktime'


class VideoCreate(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    content_type: ContentType
    """
    MP4, QuickTime (.mov) or WebM. The video inside must be H.264, H.265 (HEVC) or VP9.
    """
    size_bytes: int
    """
    Exact size of the file you are about to send. It is signed into the grant, so the storage endpoint refuses a body that exceeds it -- an understated size fails the PUT rather than the reservation.
    """
    content_hash: str | None = None
    """
    SHA-256 of the bytes, hex. Optional, and worth sending: when we already hold this exact content the response says `skip_upload` and there is nothing to transfer.
    """
    duration_sec: float | None = None
    """
    Length of the clip in seconds. Recorded on the video, and CHECKED: a value over the 15-second analysis limit is refused here rather than later, when there is still a file in front of you to trim.
    """
    width: int | None = None
    """
    Optional metadata recorded on the video.
    """
    height: int | None = None
    """
    Optional metadata recorded on the video.
    """
    codec: str | None = None
    """
    The video sample format from the file's own header -- the four-character tag in the container's sample description, such as `avc1` (H.264), `hvc1` (H.265) or `av01` (AV1). ffprobe's spelling (`h264`, `hevc`, `av1`) is understood too.
    Optional, and worth sending: only H.264, H.265 and VP9 can be analyzed, and a codec named here that cannot be is refused before a record exists or an upload slot is spent. A codec we do not recognise is never a refusal -- it simply proceeds to the server-side check on `complete`.
    """
    container: Container | None = None
    """
    What the container really is, from its `ftyp` brand. Send it when you know: a QuickTime (`.mov`) file renamed to `.mp4` is named in the refusal it produces, which is otherwise very hard to act on.
    """


class VideoReservation(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    video_id: str
    """
    Reference this as the evaluation's `video.upload_id`, once the video reaches `ready`.
    """
    cdn_url: str
    """
    Where the bytes will be readable once the upload completes.
    """
    upload_path: str | None = None
    """
    Where to PUT the bytes. A path or absolute URL on separate storage infrastructure, valid for 15 minutes, carrying its own signed grant -- send no `Authorization` header with it. Absent when `skip_upload` is true.
    """
    skip_upload: bool | None = None
    """
    Present and true when `content_hash` matched content we already hold. Skip straight to referencing `video_id`: there is nothing to upload and no completion call to make.
    """


class Video(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    id: str
    object: Literal['video'] | None = None
    status: VideoStatus
    cdn_url: str
    duration_sec: float | None = None
    width: int | None = None
    height: int | None = None
    size_bytes: int | None = None
    created: int | None = None
    """
    Unix seconds.
    """


class VideoUrlRef(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    url: str
    """
    Public HTTP or HTTPS URL for an MP4 video.
    """


class VideoBase64Ref(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    b64_json: str = Field(..., json_schema_extra={'contentEncoding': 'base64'})
    """
    Base64-encoded video bytes, sent inline with the request. Standard or URL-safe base64; a `data:video/mp4;base64,` prefix is accepted.
    Up to the same 50 MiB file limit as the other two (about 67 MB as base64). The bytes are stored and checked exactly like an upload, so the same duration, size and codec limits apply. Send the header `Content-Length` (every HTTP client does unless it streams): a body without it is held to the 2 MB limit. A body over the limit is rejected with 413 `body_too_large`, which is permanent. When the service is busy with other large inline bodies it answers 529 `service_overloaded` with `Retry-After`; nothing is charged.
    """


class VideoUploadRef(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    upload_id: str
    """
    The `video_id` of a video you uploaded and whose status has reached `ready`. See `POST /v1/videos`.
    """


class EvaluationRequestInput(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    video: VideoUrlRef | VideoUploadRef | VideoBase64Ref
    """
    How to give us the video. Exactly one of the three, and the choice is mostly about size.
    `upload_id` is the general answer: upload the file first (three calls, one of them straight to storage -- see `POST /v1/videos`) and reference it here. Nothing is sent twice when a request is retried, and a large file costs a third less on the wire than as base64.
    `url` is the shortcut when the video is already hosted somewhere we can GET. Note that it has to be publicly reachable; we send no credentials.
    `b64_json` sends the bytes inline in one call, up to the same 50 MiB limit. For many large files at once, `upload_id` uses less bandwidth (no base64 overhead) and can be retried without re-sending the clip.
    """
    prompt: str | None = None
    """
    What the video was meant to show. Omit it for visual-glitch detection only. A nonblank prompt also enables prompt alignment by default. Required with `galileo2-pm`, which checks prompt alignment only: a missing or blank prompt is refused with `400 missing_prompt`. Up to 500 words (whitespace-delimited); no `maxLength` is declared because the limit is counted in words, not characters.
    """


class EvaluationCreate(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    model: ModelId
    input: EvaluationRequestInput
    model_version: str | None = None
    """
    Optional concrete serving version pin; separate from the public model name.
    """
    glitch_types: list[GlitchType] | None = None
    """
    Detectors to run. Defaults to those supported by the supplied prompt and the chosen model. Only detectors the model runs are accepted (its `detectors` in `GET /v1/models`): `visual_glitch` with `galileo2-pm`, or from an account without Galileo access, is refused with `400 unsupported_glitch_type`.
    """
    metadata: dict[str, Any] | None = None
    """
    JSON metadata echoed on the evaluation; at most 8192 serialized bytes.
    """


class LegacyEvaluationCreate(BaseModel):
    """
    Legacy flat request body. New clients should use model and input.
    """

    model_config = ConfigDict(
        extra='ignore',
    )
    model: ModelId | None = None
    model_version: str | None = None
    """
    Concrete model version to run. The deployment default applies when omitted.
    """
    prompt: str | None = None
    """
    What the video was meant to show. OPTIONAL, and what it decides is which detectors run: send one and the clip is checked against it, omit it (or send an empty or whitespace-only string) and only `visual_glitch` runs. The run is priced accordingly — one detector instead of two — so an unprompted submission costs less. Up to 500 words (whitespace-delimited); no `maxLength` is declared because the limit is counted in words, not characters.

    It was REQUIRED between 2026-08-27 and 2026-08-30, refusing a blank value with `missing_prompt`. That is reverted: a clip you want checked for visual defects needed a sentence invented for it, and the invented sentence was then measured against the clip by `prompt_misalignment` and billed for.

    Not trimmed on storage — `prompt_segment.char_start` indexes into it as sent and reports quote it back. Only the emptiness test trims.
    """
    video: VideoUrlRef | VideoUploadRef | VideoBase64Ref
    """
    How to give us the video. Exactly one of the three, and the choice is mostly about size.
    `upload_id` is the general answer: upload the file first (three calls, one of them straight to storage -- see `POST /v1/videos`) and reference it here. Nothing is sent twice when a request is retried, and a large file costs a third less on the wire than as base64.
    `url` is the shortcut when the video is already hosted somewhere we can GET. Note that it has to be publicly reachable; we send no credentials.
    `b64_json` sends the bytes inline in one call, up to the same 50 MiB limit. For many large files at once, `upload_id` uses less bandwidth (no base64 overhead) and can be retried without re-sending the clip.
    """
    glitch_types: list[GlitchType] | None = None
    """
    Which detectors to run. When omitted the server derives the list from the prompt: `[visual_glitch, prompt_misalignment]` with one, `[visual_glitch]` without.

    There is no fixed default any more. Naming `prompt_misalignment` without a prompt is refused with `missing_prompt` rather than silently narrowed — a run billed for a detector it did not include is not one the caller can check.
    """
    metadata: dict[str, Any] | None = None
    """
    JSON metadata echoed on the evaluation. Serialized size must not exceed 8192 bytes.
    """


class TimePoint(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    frame: int
    sec: float
    timecode: str


class BoundingBox(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    xmin: float
    ymin: float
    xmax: float
    ymax: float


class BoxKeyframe(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    frame: int
    sec: float
    box: BoundingBox


class GlitchRegion(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    start: TimePoint
    end: TimePoint
    boxes: list[BoxKeyframe] | None = None
    """
    The per-frame track.
    An EMPTY array is the model's own answer: it located this finding in time but not in frame, which is a real finding and not an error.
    ABSENT is a different statement -- this response does not carry the track. Only `GET /v1/evaluations` asked for with `?omit=boxes` answers that way; a create and a retrieve always carry it. Do not render "no box" for the absent case.
    `start` and `end` are required either way, so a finding can always be placed in time.
    """


class PromptSegment(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    text: str
    """
    The prompt text this finding is about, copied exactly.
    """
    char_start: int
    """
    Zero-based position in the prompt, as sent, where `text` starts. Counted in UTF-16 code units, the same as JavaScript string indexes.
    """
    char_end: int
    """
    Position just after the last character of `text`, so `prompt.slice(char_start, char_end) === text`.
    """


class GlitchSource(Enum):
    """
    Who produced this finding. Absent means the model, which is the common case -- the field is only set explicitly where a human annotated something the model missed, so treat its absence as `model` rather than as unknown.
    Deliberately NOT declared with a `default`. A default reads to a code generator as "the server always sends this", and it does not: the value is omitted, not defaulted, and a generated type that made it required would be wrong on almost every finding.
    """

    model = 'model'
    human = 'human'


class VisualGlitch(BaseModel):
    """
    A visual-glitch finding. Returned only to accounts with Galileo access, on evaluations that ran `galileo`.
    """

    model_config = ConfigDict(
        extra='ignore',
    )
    id: str
    type: Literal['visual_glitch']
    description: str
    source: GlitchSource | None = None
    region: GlitchRegion | None = None
    """
    Where in the video this finding is, with per-frame boxes.
    Absent on a finding the detector localised no further than the clip.
    """


class PromptMisalignment(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    id: str
    type: Literal['prompt_misalignment']
    description: str
    source: GlitchSource | None = None
    prompt_segment: PromptSegment | None = None
    """
    The span of your prompt this finding is about.
    """
    severity: int | None = None
    """
    How far a prompt requirement was from being realized, from 1 to 4. Higher is worse: 1 is a minor mismatch (mostly matches), 2 a clear mismatch (partly matches), 3 barely matches, and 4 means missing, contradicted, or not checkable against the video. It reads in the OPPOSITE direction from a score, which is the one thing worth getting right before you threshold on it.
    A requirement the video fully matches is not reported, so every finding you receive is a mismatch of some degree.
    There is deliberately no `confidence` beside it. That is the model's certainty about its own answer -- a different axis, not stable across releases, and not calibrated for anyone outside to threshold on.
    Optional: a finding from an older pipeline may carry no score.
    """


class EvaluationSummary(BaseModel):
    """
    Counts over the findings this run REPORTED. `false` means "this detector reported nothing", which is not the same as "this detector found nothing": a run submitted without a prompt does not run `prompt_misalignment` at all, and reports `has_prompt_misalignment: false` exactly as a run that checked and found the prompt fully delivered does.

    `detectors[]` is the field that tells those apart, and is the one to read before presenting either as a verdict. These two booleans are kept as required non-nullable for compatibility — every existing consumer reads them as plain booleans — rather than growing a third state here.

    `has_visual_glitch` is present only for accounts with Galileo access. For every other account it is absent, `num_glitches` counts the findings that are returned, and evaluations created earlier with `galileo` read back without their visual-glitch findings.
    """

    model_config = ConfigDict(
        extra='ignore',
    )
    num_glitches: int
    has_visual_glitch: bool | None = None
    """
    Present only for accounts with Galileo access.
    """
    has_prompt_misalignment: bool


class VideoInfo(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    duration_sec: float
    width: int
    height: int
    fps: float
    num_frames: int


class Timing(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    e2e_ms: int
    """
    Milliseconds from submission to the terminal answer, measured by the service. This is what you waited: it includes our queueing, fetching the video, and the model's own time.
    One number rather than a breakdown, deliberately. The finer measurements are the model server's own clock in its own units, and a number read from the wrong level is wrong by three orders of magnitude rather than plausibly close.
    """
    mock: dict[str, float] | None = None
    """
    Present ONLY on a synthetic run — one submitted against the ideal-model mock — and absent from every real evaluation. It reports what the mock measured about the record it generated: `record_bytes`, the serialized size of that record, and `hold_s`, the delay the request asked it to wait.
    Here because a capacity measurement has to state the payload distribution it actually saw beside whatever ceiling it found, and deriving that from the request's knobs afterwards is the wrong way round: the knobs are a range, the run had a value.
    """
    served: dict[str, float] | None = None
    """
    Present ONLY on a synthetic run, alongside `mock`, and absent from every real evaluation. Where that run's time went according to the stand-in that served it: `took_s`, `admission_wait_s`, `e2e_wall_s`, `work_s`, `concurrency`.
    SECONDS, on a different clock from `e2e_ms` above, which is why they are nested here rather than listed beside it. Each is smaller than `e2e_ms`, so quoting one of them as how long a run took understates the wait by exactly the queue.
    A real evaluation reports `e2e_ms` alone. These are here so a capacity measurement can attribute latency by layer — the gap between our clock and the server's is only computable when both are reported — and that is a question about our own pipeline rather than about a customer's run.
    """


class EvaluationUsage(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    video_seconds: float
    billable_units: float
    """
    What this evaluation was charged, in credits (one credit is $0.01), after any promotional discount. Can carry up to 4 decimals: an 8-second `galileo2-pm` video at list price is `0.5334` ($0.005334).
    """


class DetectorError(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    code: str
    message: str


class DetectorState(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    detector: GlitchType
    status: DetectorStatus
    error: DetectorError | None = None


class EvaluationFailure(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    type: str
    code: str
    message: str
    request_id: str


class Input(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    prompt: str
    video: VideoInfo


class EvaluationCounts(BaseModel):
    """
    How many evaluations exist in each status, over the same owner and video scope as the request and deliberately IGNORING `limit`, `offset` and `status`.
    This is what a pager needs. Inferring the end of a list from "was the page full" is wrong at exactly the boundary paging exists to make honest, and a bare total could not tell you the page count for a filtered view.
    """

    model_config = ConfigDict(
        extra='ignore',
    )
    __annotations__ = {
        '__pydantic_extra__': Dict[str, int],
    }
    pending_clip: int | None = None
    queued: int | None = None
    processing: int | None = None
    completed: int | None = None
    partial: int | None = None
    failed: int | None = None


class RateLimitWindow(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    limit: int
    used: int
    remaining: int
    reset_at: int | None
    reset_in_sec: int | None
    window_sec: int
    unlimited: bool


class QuotaScopes(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    detect: RateLimitWindow
    generate: RateLimitWindow
    upload: RateLimitWindow


class QuotaReport(RateLimitWindow):
    model_config = ConfigDict(
        extra='ignore',
    )
    scopes: QuotaScopes


class RateLimitDefinition(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    max: int
    window_sec: int


class ApiKeySummary(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    name: str
    prefix: str
    last4: str


class ModelBuild(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    id: str
    """
    Deployment build identifier; distinct from the public model name.
    """
    label: str
    version: str | None
    """
    The build the model runs, or NULL when that is not ours to state.
    Null when the version belongs to the cluster serving the model: answering from our side would mean publishing a number nobody checked. Nothing keys a run on this -- an evaluation carries its own `model_version`, taken from the submission that resolved it, and that is the one to read.
    """
    note: str | None = None


class Input1(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    formats: list[str]
    max_duration_sec: float
    max_file_bytes: int


class Model(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    id: EvaluationModelId
    """
    An account without Galileo access sees `galileo2-pm` only. Accounts with Galileo access also see `galileo`, so a client must not reject it.
    """
    object: Literal['model']
    version: str | None
    """
    The build the model runs, or NULL when that is not ours to state.
    Null when the version belongs to the cluster serving the model: answering from our side would mean publishing a number nobody checked. Nothing keys a run on this -- an evaluation carries its own `model_version`, taken from the submission that resolved it, and that is the one to read.
    """
    detectors: list[GlitchType]
    """
    The detectors this model runs, and so the values its `glitch_types` may take. `["prompt_misalignment"]` for `galileo2-pm`.
    """
    input: Input1


class ModelList(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    object: Literal['list']
    builds: list[ModelBuild]
    default_build: str | None
    """
    The build an evaluation gets when it names no `model_version`, or NULL when that is the cluster's to state — see `Model.version`. Describes the deployment; it is not what a run is filed under.
    """
    data: list[Model]


class PerSecondByDetector(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    visual_glitch: float | None = None
    prompt_misalignment: float | None = None


class PricingRates(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    per_second_per_detector: float
    per_second_by_detector: PerSecondByDetector | None = None
    cache_hit_rate: float
    assumed_duration_sec: float
    generation_from_catalog: bool | None = None
    flat_per_run: float | None = None
    """
    What a whole analysis costs, whatever its length and whichever detectors run — 10 credits ($0.10) on the v4 card. WHEN THIS IS PRESENT IT IS THE WHOLE PRICE: the per-second fields above, the cache multiplier and the minimum all stop applying. They remain on the card because an account on an older one is charged by them, so a client pricing a run locally must check this field first.
    """
    per_second_per_run: float | None = None
    """
    What one second of clip costs for the whole analysis, whichever detectors run — 1 credit ($0.01) per second on the current card. The price of a run is this times the clip's duration rounded to the nearest whole second (at least 1), rounded to a whole credit and floored at `minimum`. Like `flat_per_run` it is the whole price: the per-detector fields and the cache multiplier stop applying. Check `flat_per_run` first, then this, and only then the per-detector fields.
    """
    per_second_per_run_by_model: dict[str, float] | None = None
    """
    Credits per second of clip for a model with a price of its own, keyed by model. When the run's model is listed here, this is the whole price and is checked before every other field: the clip's duration rounded to the nearest whole second (at least 1), times this rate, rounded up to a whole credit, never below 1 credit. `galileo2-pm` is $0.04 per minute of clip (`0.04 * 100 / 60` credits per second), so on such a card any clip up to 15 seconds costs 1 credit ($0.01). When `exact_per_run_by_model` is `true`, the round-up to a whole credit and the 1-credit floor do not apply; see that field.
    """
    exact_per_run_by_model: bool | None = None
    """
    When `true`, a run priced by `per_second_per_run_by_model` is billed on its exact length: the clip's duration rounded to the nearest whole second (at least 1), times the model's rate, rounded up to the next $0.000001 (0.0001 credit). There is no round-up to a whole credit and no 1-credit minimum. For `galileo2-pm` a 5-second clip is 0.3334 credits ($0.003334) and an 8-second clip 0.5334 credits ($0.005334). Charged amounts and balances can therefore carry up to 4 decimals in credits. Absent means the round-up rule in `per_second_per_run_by_model` applies. These rates are list prices: a promotional discount, when one applies, is taken off when the run is charged and shows in `usage.billable_units`.
    """


class Credits(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    credits: float
    """
    Balance in credits. One credit is $0.01. Can carry up to 4 decimals. See Account.credits.
    """
    usd: str = Field(..., examples=['10.00'])
    """
    The same balance as money, e.g. "10.00". See Account.usd.
    """
    pricing: PricingRates
    unlimited: bool
    per_generated_sec: float


class ComponentState(Enum):
    operational = 'operational'
    degraded = 'degraded'
    down = 'down'
    unknown = 'unknown'


class ComponentStatus(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    key: str
    name: str
    description: str
    state: ComponentState
    detail: str
    latency_ms: float | None


class SystemStatus(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    state: ComponentState
    checked_at: int
    components: list[ComponentStatus]


class ErrorType(Enum):
    invalid_request_error = 'invalid_request_error'
    authentication_error = 'authentication_error'
    rate_limit_error = 'rate_limit_error'
    api_error = 'api_error'


class ErrorCode(Enum):
    invalid_body = 'invalid_body'
    unknown_model = 'unknown_model'
    missing_video = 'missing_video'
    missing_prompt = 'missing_prompt'
    prompt_too_long = 'prompt_too_long'
    prompt_refused = 'prompt_refused'
    invalid_glitch_types = 'invalid_glitch_types'
    unsupported_glitch_type = 'unsupported_glitch_type'
    model_not_available = 'model_not_available'
    video_too_long = 'video_too_long'
    invalid_video = 'invalid_video'
    body_too_large = 'body_too_large'
    not_found = 'not_found'
    not_implemented = 'not_implemented'
    insufficient_credits = 'insufficient_credits'
    missing_api_key = 'missing_api_key'
    invalid_api_key = 'invalid_api_key'
    unauthenticated = 'unauthenticated'
    rate_limited = 'rate_limited'
    concurrency_limit = 'concurrency_limit'
    internal_error = 'internal_error'
    service_overloaded = 'service_overloaded'
    model_unavailable = 'model_unavailable'
    video_unfetchable = 'video_unfetchable'
    model_output_invalid = 'model_output_invalid'
    model_timeout = 'model_timeout'
    run_abandoned = 'run_abandoned'


class Error(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    type: ErrorType
    code: ErrorCode
    message: str
    request_id: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    error: Error
    quota: RateLimitWindow | None = None


class EvaluationResult(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    glitches: list[
        Annotated[VisualGlitch | PromptMisalignment, Field(discriminator='type')]
    ]
    summary: EvaluationSummary


class Evaluation(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    id: str
    object: Literal['evaluation']
    model: EvaluationModelId
    model_version: str
    output_schema_version: str
    created: int
    """
    Unix timestamp in seconds.
    """
    status: EvaluationStatus
    input: Input
    usage: EvaluationUsage
    result: EvaluationResult | None
    error: EvaluationFailure | None = None
    """
    Why the run failed, on a `failed` one. NULL on a run that did not fail, and ABSENT on rows written before this field existed.
    Not in `required`, and that is a correction rather than a preference: it was, and the older rows in the store do not carry the key at all. A client that enforced the contract at runtime — the Python one does, since its models validate — raised on any page deep enough to reach them, while the TypeScript client passed because its types are erased before a response is ever seen. So the contract was not merely wrong, it was wrong in a way that only one of the two clients could report.
    Test for a VALUE, not for the key.
    """
    detectors: list[DetectorState] | None = None
    """
    Per-detector state. Older evaluations may omit this field.
    """
    video_id: str | None = None
    """
    Stored video identifier when the evaluation used an uploaded video.
    """
    video_url: str | None = None
    """
    The hosted url the evaluation analysed, when it was submitted with `video.url`. The counterpart to `video_id`: exactly one of the two is set, and both are null for an inline (`b64_json`) run.
    It is the url you sent, recorded so the run can say what it judged -- not a promise that it still resolves. Absent on runs filed before this field existed, and not recoverable for them.
    """
    attempt: int | None = None
    """
    Which try this is. 1 for a run submitted directly; 2 or more for one produced by `POST /v1/evaluations/{evaluation_id}/retry`. There is a ceiling, so a clip that keeps failing under the same instructions stops being retryable rather than being retried forever.
    """
    timing: Timing | None = None
    """
    How long this run took. NULL when nothing was measured -- which is every run settled before it was recorded, and is not backfillable -- and NULL for every account that is not one of Physion's own: the run's measured duration is internal and is not returned to customers.
    Null and never 0. A run whose latency nobody recorded and a run that took no time are different claims, and only one of them is true.
    NOT in `required`, for the same reason `error` is not: during a rolling deploy some tasks are still the older build, and a response from one of those carries no such key. A client that enforces the contract at runtime -- the Python one does -- would raise on those responses, and it would raise only during a deploy, which is the worst time to be debugging a client. Test for a VALUE, not for the key.
    """
    metadata: dict[str, Any] | None = None
    """
    Whatever you passed on create, echoed back. NULL when you passed nothing -- the key is always present, its value says whether there was any.
    Only found by submitting through the API. Every evaluation created in the console carries metadata, so a contract checked against console traffic alone looked correct here.
    """


class EvaluationList(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    object: Literal['list']
    data: list[Evaluation]
    counts: EvaluationCounts | None = None


class RateLimits(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    detect: RateLimitDefinition
    generate: RateLimitDefinition
    upload: RateLimitDefinition


class AccountLimits(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    requests_per_min: int
    window_sec: int
    max_concurrent_jobs: int
    max_concurrent_jobs_by_model: dict[str, int] | None = None
    """
    Not returned to API keys, whose `max_concurrent_jobs` is already the `galileo2-pm` allowance. Present for console sessions when the deployment offers more than one model with its own allowance.
    """
    rate_limits: RateLimits


class Account(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
    )
    object: Literal['user']
    id: str | None
    email: str | None
    name: str | None
    tier: str
    credits: float
    """
    Balance in credits. One credit is $0.01. Can carry up to 4 decimals (a ten-thousandth of a credit is $0.000001), because some runs are billed in fractions of a cent.
    """
    usd: str = Field(..., examples=['10.00'])
    """
    The same balance as money, e.g. "10.00": always 2 decimals, rounded down to the cent. Credits are what a client should compute with; this is what it should show a person.
    """
    unlimited: bool
    limits: AccountLimits
    api_key: ApiKeySummary | None = None


# ---------------------------------------------------------------------------
# Appended by scripts/generate_models.py -- see _append_glitch_alias there.
# ---------------------------------------------------------------------------

Glitch = VisualGlitch | PromptMisalignment
"""One finding: a visual glitch, or a prompt misalignment.

A union, not a class. Which fields a finding carries depends on its `type`, so
narrow on that and the rest follows:

    if finding.type is GlitchType.prompt_misalignment:
        finding.severity
    else:
        finding.region
"""
