"""EXIT free research API — minimal client for agents and scripts (Python standard library only).

The access key comes from the EXIT_API_KEY environment variable (get it in a browser at https://api.exit-protocol.io); it is never
printed, logged or returned. Account actions (enrol, rotate, revoke) stay in the browser on purpose. Every research call sends a fresh
X-EXIT-Request-Id; nothing is retried automatically (each attempt counts against the account's daily limits).

Since 1.4.0 every research call takes request_id= and log_bind=. A read can take up to a minute. When the reply does not arrive, the error
carries the request id: ask again with the same arguments and the same id. The service counts one id once and returns the finished answer.
"""
import hashlib
import http.client
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime

MAX_RESPONSE = 2 * 1024 * 1024
READ_TIMEOUT = 30            # seconds; stored reads
RESEARCH_TIMEOUT = 75        # seconds; a contract read may take 60 seconds of provider time
MAX_TIMEOUT = 120


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


DEFAULT_BASE = "https://api.exit-protocol.io"
SUBJECTS = ("usdc-mint-authorities", "pyusd-mint-authorities", "pump-fun-program-upgrade-authority")
_MINT = re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}")
_RID = re.compile(r"[\x21-\x7e]{1,64}")
_DELIVERY = re.compile(r"[1-9][0-9]{0,17}")
_RECEIVER = re.compile(r"hook-[0-9a-f]{24}")
_EVM = re.compile(r"0x[0-9a-fA-F]{40}")
_KEY = re.compile(r"exit_free_[A-Za-z0-9_-]{43}")
_RECORD = re.compile(r"rr-[0-9a-f]{24}")
_WATCH = re.compile(r"watch-[0-9a-f]{24}")
_CODE = re.compile(r"[A-Z][A-Z0-9_]{0,127}")
_SIGNATURE = re.compile(r"[1-9A-HJ-NP-Za-km-z]{64,88}")
_BINDING = re.compile(r"[A-Za-z0-9_-]{1,65536}")
_STATES = ("OPEN", "RESULT_READY", "REASON_RECORDED")


MAX_JSON_DEPTH = 128


def too_deep(text):
    """True when arrays and objects nest beyond MAX_JSON_DEPTH. Python 3.12 parses far deeper than earlier versions, so the limit is explicit, not left to the interpreter's recursion limit."""
    depth, inside, escaped = 0, False, False
    for ch in text:
        if inside:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == '"':
                inside = False
        elif ch == '"':
            inside = True
        elif ch in '[{':
            depth += 1
            if depth > MAX_JSON_DEPTH:
                return True
        elif ch in ']}':
            depth -= 1
    return False


class ExitError(Exception):
    """A refusal or failure from the service (status 0 = refused locally before any request; status -1 = the request was sent and the reply could not be read, so an attempt may have been spent). research_record is the research
    record the service opened for this unresolved request ({id, state, gap}), or None. request_id is the id of the request that was sent, or None."""

    def __init__(self, status, error, research_record=None, request_id=None):
        super().__init__(f"{status} {error}")
        self.status, self.error, self.research_record, self.request_id = status, error, research_record, request_id


class ExitConnectionError(ExitError, OSError):
    """The connection failed: status 0 SERVICE_NOT_REACHED (nothing was sent) or -1 REPLY_NOT_RECEIVED (the request was sent, no reply came in
    time). Also an OSError, as in the versions before 1.4.0."""


def _own_id(value):
    # the caller's own request id, or True for a fresh one
    if value is None:
        return True
    if not isinstance(value, str) or not _RID.fullmatch(value):
        raise ExitError(0, "a request id is 1 to 64 printable ASCII characters without spaces")
    return value


def _shape(value):
    # a service label, accepted only in its documented shape
    return value if isinstance(value, str) and _CODE.fullmatch(value) else None


def _record(h):
    """The research-record headers of a response, accepted only in their documented shape."""
    rid, state, gap = h.get("X-EXIT-Research-Record"), h.get("X-EXIT-Research-Record-State"), h.get("X-EXIT-Research-Gap")
    if not (isinstance(rid, str) and _RECORD.fullmatch(rid)):
        return None
    return {"id": rid, "state": state if state in _STATES else None, "gap": gap if isinstance(gap, str) and _CODE.fullmatch(gap) else None}


def _instant(name, value):
    try:
        dt = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ExitError(0, f"{name} must be an ISO-8601 instant") from None
    if dt.tzinfo is None:
        raise ExitError(0, f"{name} needs an explicit timezone, e.g. 2026-08-01T00:00:00+00:00")
    if not re.fullmatch(r"[0-9TZ:+. -]+", value):
        raise ExitError(0, f"{name} must be an ISO-8601 instant")
    return value


class Client:
    def __init__(self, key=None, base=None, timeout=None):
        self.base = (base or os.environ.get("EXIT_API_BASE") or DEFAULT_BASE).rstrip("/")
        u = urllib.parse.urlsplit(self.base)
        official = u.scheme == "https" and u.hostname == "api.exit-protocol.io" and u.port in (None, 443)
        local = u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost", "::1")
        if not (official or local) or u.username or u.password or u.path or u.query or u.fragment:
            raise ValueError("EXIT_API_BASE must be the official HTTPS origin (loopback HTTP only for local testing)")
        if timeout is not None and (not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or not 0 < timeout <= MAX_TIMEOUT):
            raise ValueError(f"timeout must be greater than 0 and at most {MAX_TIMEOUT} seconds")
        self._opener = urllib.request.build_opener(_NoRedirect(), *([urllib.request.ProxyHandler({})] if local else []))
        self._key = key if key is not None else os.environ.get("EXIT_API_KEY", "")
        self.timeout = READ_TIMEOUT if timeout is None else timeout
        self.research_timeout = RESEARCH_TIMEOUT if timeout is None else timeout

    def __repr__(self):
        return f"Client(base={self.base!r}, key={'set' if self._key else 'missing'})"

    def _call(self, method, path, query=None, auth=True, request_id=False, log_bind=False):
        url = self.base + path + ("?" + urllib.parse.urlencode(query) if query else "")
        headers = {"User-Agent": "exit-agent-client/1", "Accept": "application/json"}
        if auth:
            if not _KEY.fullmatch(self._key or ""):
                raise ExitError(0, "EXIT_API_KEY is missing or not an EXIT access key")
            headers["Authorization"] = "Bearer " + self._key
        if not isinstance(log_bind, bool):
            raise ExitError(0, "log_bind must be True or False")
        rid = request_id if isinstance(request_id, str) else str(uuid.uuid4()) if request_id else None
        if rid:
            headers["X-EXIT-Request-Id"] = rid
        if log_bind:
            headers["X-EXIT-Log-Bind"] = "1"
        req = urllib.request.Request(url, data=b"" if method == "POST" else None, headers=headers, method=method)
        try:
            with self._opener.open(req, timeout=self.research_timeout if rid else self.timeout) as r:
                status, raw, h = r.status, r.read(MAX_RESPONSE + 1), r.headers
        except urllib.error.HTTPError as e:
            try:
                with e:
                    status, raw, h = e.code, e.read(MAX_RESPONSE + 1), e.headers
            except http.client.HTTPException:
                raise ExitError(e.code, "BAD_HTTP_RESPONSE", _record(e.headers), rid) from None
            except OSError:
                raise ExitConnectionError(-1, "REPLY_NOT_RECEIVED", _record(e.headers), rid) from None
        except http.client.HTTPException:
            raise ExitError(-1, "BAD_HTTP_RESPONSE", None, rid) from None
        except urllib.error.URLError:             # raised while connecting or sending: the service never had the whole request
            raise ExitConnectionError(0, "SERVICE_NOT_REACHED", None, rid) from None
        except OSError:                           # the request was sent; the reply did not come in time or broke off
            raise ExitConnectionError(-1, "REPLY_NOT_RECEIVED", None, rid) from None
        if 300 <= status < 400:
            raise ExitError(status, "REDIRECT_REFUSED", None, rid)
        if len(raw) > MAX_RESPONSE:
            raise ExitError(status, "RESPONSE_TOO_LARGE", None, rid)
        try:
            text = raw.decode(json.detect_encoding(raw), "surrogatepass")
            if too_deep(text):
                raise ValueError()
            value = json.loads(text)
        except (ValueError, RecursionError):      # deeply nested JSON is a refused response, not a crash
            raise ExitError(status, "NON_JSON_RESPONSE", _record(h), rid) from None
        if status >= 400:
            code = value.get("error", "ERROR") if isinstance(value, dict) else "ERROR"
            if not isinstance(code, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,127}", code):
                code = "SERVICE_ERROR"
            raise ExitError(status, code, _record(h), rid)
        out = {"meta": {"http_status": status, "research_state": _shape(h.get("X-EXIT-Research-State")),
                        "replayed": h.get("X-EXIT-Replayed") == "1", "request_id": rid, "research_record": _record(h),
                        "research_intake_full": h.get("X-EXIT-Research-Intake") == "FULL"}, "value": value}
        if log_bind:                              # what exit_log_verify.py leaf needs later: the header value and the exact body
            bound = h.get("X-EXIT-Log-Binding")
            out["meta"]["log_binding"] = bound if isinstance(bound, str) and _BINDING.fullmatch(bound) else None
            out["meta"]["body_sha256"] = hashlib.sha256(raw).hexdigest()
            out["exact_body"] = text
        return out

    # --- service and account (read-only) ---
    def status(self):
        return self._call("GET", "/v0/early-access", auth=False)

    def usage(self):
        return self._call("GET", "/v0/early-access/usage")

    def freshness(self):
        return self._call("GET", "/v0/freshness")

    # --- research ---
    def mint_controls(self, mint, request_id=None, log_bind=False):
        """Any Solana token mint: one finalized read of mint/freeze/supported Token-2022 authorities and their holder accounts."""
        if not isinstance(mint, str) or not _MINT.fullmatch(mint):
            raise ExitError(0, "a Solana mint address (base58, 32-44 characters) is required")
        return self._call("GET", "/v0/research/solana/mint", {"mint": mint}, request_id=_own_id(request_id), log_bind=log_bind)

    def contract_controls(self, address, request_id=None, log_bind=False):
        """Any Ethereum contract: proxy implementation/admin, the owner() getter as an observation and the named holders' account types
        at one finalized block (answered only where the service reports live_contract_research)."""
        if not isinstance(address, str) or not _EVM.fullmatch(address):
            raise ExitError(0, "an Ethereum contract address (0x + 40 hex characters) is required")
        if not self.status()["value"].get("live_contract_research", False):
            raise ExitError(0, "ETHEREUM_RESEARCH_NOT_ENABLED")
        return self._call("GET", "/v0/research/ethereum/contract", {"address": address}, request_id=_own_id(request_id), log_bind=log_bind)

    # --- research records and pull-model watches (where the service reports research_records) ---
    def _records_enabled(self):
        if not self.status()["value"].get("research_records", False):
            raise ExitError(0, "RESEARCH_RECORDS_NOT_ENABLED")

    def research_records(self):
        """This key's research records (unanswered questions): id, state, gap, subject, times. Reading spends no research attempt."""
        self._records_enabled()
        return self._call("GET", "/v0/research/records")

    def research_record(self, record_id):
        """One record: state (OPEN, RESULT_READY, REASON_RECORDED), gap, recorded reason, follow-ups used, next possible check and,
        for 24 hours, a verified result. Another key's record answers exactly like an unknown id."""
        if not isinstance(record_id, str) or not _RECORD.fullmatch(record_id):
            raise ExitError(0, "a research record id (rr- + 24 hex characters) is required")
        self._records_enabled()
        return self._call("GET", "/v0/research/record", {"id": record_id})

    def check_research_record(self, record_id):
        """Explicitly re-check an OPEN record (provider failures only: at most three times, at least an hour apart). It counts as one
        research attempt; a record without a follow-up path is refused (409 RESEARCH_CHECK_NOT_AVAILABLE)."""
        if not isinstance(record_id, str) or not _RECORD.fullmatch(record_id):
            raise ExitError(0, "a research record id (rr- + 24 hex characters) is required")
        self._records_enabled()
        return self._call("POST", "/v0/research/record", {"id": record_id}, request_id=True)

    def watches(self):
        """This key's watched Solana mints with their recorded authority changes (no reading happens here)."""
        self._records_enabled()
        return self._call("GET", "/v0/research/watch")

    def add_watch(self, mint):
        """Watch a Solana token mint for authority changes (at most three per key; a watch ends after seven days). Adding reads nothing."""
        if not isinstance(mint, str) or not _MINT.fullmatch(mint):
            raise ExitError(0, "a Solana mint address (base58, 32-44 characters) is required")
        self._records_enabled()
        return self._call("POST", "/v0/research/watch", {"mint": mint})

    def check_watch(self, watch_id):
        """Explicitly re-read a watched mint now (at most every six hours, even after a failed attempt; counts as one research attempt).
        Changes are semantic authority/holder changes with evidence; an incomplete read records no change. Not continuous monitoring."""
        if not isinstance(watch_id, str) or not _WATCH.fullmatch(watch_id):
            raise ExitError(0, "a watch id (watch- + 24 hex characters) is required")
        self._records_enabled()
        return self._call("POST", "/v0/research/watch", {"id": watch_id}, request_id=True)

    def stop_watch(self, watch_id):
        """Stop a watch (its stored changes are deleted)."""
        if not isinstance(watch_id, str) or not _WATCH.fullmatch(watch_id):
            raise ExitError(0, "a watch id (watch- + 24 hex characters) is required")
        self._records_enabled()
        return self._call("DELETE", "/v0/research/watch", {"id": watch_id})

    # --- readers added 2026-10-29 … 2026-11-02 (v4 of the agent tools; all bearer, one X-EXIT-Request-Id each) ---
    def freeze_status(self, address, request_id=None, log_bind=False):
        """One Ethereum address against the USDT, USDC and PYUSD issuer lists at one finalized block (schema exit.stablecoin-freeze-research/1)."""
        if not isinstance(address, str) or not _EVM.fullmatch(address):
            raise ExitError(0, "an Ethereum address (0x + 40 hex characters) is required")
        return self._call("GET", "/v0/research/ethereum/freeze", {"address": address}, request_id=_own_id(request_id), log_bind=log_bind)

    def governance(self, governance, request_id=None, log_bind=False):
        """One SPL Governance V2 account and its paired realm/config at one finalized slot (schema exit.solana-governance-research/1)."""
        if not isinstance(governance, str) or not _MINT.fullmatch(governance):
            raise ExitError(0, "a Solana governance account address (base58, 32-44 characters) is required")
        return self._call("GET", "/v0/research/solana/governance", {"governance": governance}, request_id=_own_id(request_id), log_bind=log_bind)

    def governance_proposals(self, governance, request_id=None, log_bind=False):
        """Proposals of one SPL Governance V2 account: counts by state, open ones decoded (schema exit.solana-governance-proposals-research/1)."""
        if not isinstance(governance, str) or not _MINT.fullmatch(governance):
            raise ExitError(0, "a Solana governance account address (base58, 32-44 characters) is required")
        return self._call("GET", "/v0/research/solana/governance/proposals", {"governance": governance}, request_id=_own_id(request_id), log_bind=log_bind)

    def layerzero_path(self, oapp, eid, direction, request_id=None, log_bind=False):
        """One LayerZero V2 OApp pathway on Ethereum: delegate, message libraries and verifier configuration for one remote endpoint id and
        direction (schema exit.layerzero-path-service/1)."""
        if not isinstance(oapp, str) or not _EVM.fullmatch(oapp):
            raise ExitError(0, "an OApp contract address (0x + 40 hex characters) is required")
        if not isinstance(eid, int) or isinstance(eid, bool) or not 0 < eid < 2 ** 32:
            raise ExitError(0, "a LayerZero endpoint id (positive integer) is required")
        if direction not in ("send", "receive"):
            raise ExitError(0, "direction must be 'send' or 'receive'")
        return self._call("GET", "/v0/research/ethereum/layerzero", {"oapp": oapp, "eid": eid, "direction": direction}, request_id=_own_id(request_id), log_bind=log_bind)

    def layerzero_peer(self, oapp, eid, request_id=None, log_bind=False):
        """Which peer one LayerZero V2 OApp holds for one remote endpoint id (schema exit.layerzero-peer-research/1)."""
        if not isinstance(oapp, str) or not _EVM.fullmatch(oapp):
            raise ExitError(0, "an OApp contract address (0x + 40 hex characters) is required")
        if not isinstance(eid, int) or isinstance(eid, bool) or not 0 < eid < 2 ** 32:
            raise ExitError(0, "a LayerZero endpoint id (positive integer) is required")
        return self._call("GET", "/v0/research/ethereum/layerzero/peer", {"oapp": oapp, "eid": eid}, request_id=_own_id(request_id), log_bind=log_bind)

    # --- added in 1.4.0 ---
    def launch_facts(self, mint, create_signature=None, request_id=None, log_bind=False):
        """pump.fun launch facts of one Solana mint (schema exit.solana-launch-facts/1): creation, the creation signer's buys, curve, pool,
        fee-sharing state and first movements. The service answers at most five per key and UTC day."""
        if not isinstance(mint, str) or not _MINT.fullmatch(mint):
            raise ExitError(0, "a Solana mint address (base58, 32-44 characters) is required")
        if create_signature is not None and not (isinstance(create_signature, str) and _SIGNATURE.fullmatch(create_signature)):
            raise ExitError(0, "create_signature must be a Solana transaction signature (base58)")
        query = {"mint": mint, **({"create_signature": create_signature} if create_signature else {})}
        return self._call("GET", "/v0/research/solana/launch", query, request_id=_own_id(request_id), log_bind=log_bind)

    # --- this key's own answers: graph, comparison, evidence view, log binding (no research attempt is spent) ---
    def research_graph(self, request_ids):
        """Join one to four of this key's own answers into one typed graph (schema exit.research-graph/1)."""
        ids = list(request_ids) if isinstance(request_ids, (list, tuple)) else None
        if not ids or not 1 <= len(ids) <= 4 or not all(isinstance(r, str) and _RID.fullmatch(r) for r in ids):
            raise ExitError(0, "one to four of this key's own request ids are required")
        return self._call("GET", "/v0/research/graph", [("request_id", r) for r in ids])

    def compare_answers(self, a, b):
        """Compare two of this key's own answers of the same kind (schema exit.research-comparison/1)."""
        if not all(isinstance(x, str) and _RID.fullmatch(x) for x in (a, b)) or a == b:
            raise ExitError(0, "two different request ids of this key's own answers are required")
        return self._call("GET", "/v0/research/compare", {"a": a, "b": b})

    def evidence_view(self, request_id):
        """Answer-to-source view of one of this key's own answers (schema exit.private-evidence-view/2)."""
        if not isinstance(request_id, str) or not _RID.fullmatch(request_id):
            raise ExitError(0, "a request id of this key's own answer is required")
        return self._call("GET", "/v0/research/evidence", {"request_id": request_id})

    def log_binding(self, request_id):
        """The evidence-log binding (leaf hash, index, proof availability) of one of this key's own answered requests (schema exit.log-binding/1)."""
        if not isinstance(request_id, str) or not _RID.fullmatch(request_id):
            raise ExitError(0, "a request id of this key's own answer is required")
        return self._call("GET", "/v0/research/log-binding", {"request_id": request_id})

    # --- Ethereum contract watches and owned webhook receivers ---
    def add_contract_watch(self, contract):
        """Watch an Ethereum mainnet contract for administrative-surface changes (shares the watch limits; pull checks remain the general scope)."""
        if not isinstance(contract, str) or not _EVM.fullmatch(contract):
            raise ExitError(0, "an Ethereum contract address (0x + 40 hex characters) is required")
        return self._call("POST", "/v0/research/watch", {"contract": contract}, request_id=True)

    def webhooks(self, delivery=None):
        """Own receiver, event and delivery metadata, or one own delivery payload part when a delivery id is given."""
        if delivery is not None and (not isinstance(delivery, str) or not _DELIVERY.fullmatch(delivery)):
            raise ExitError(0, "a positive decimal delivery id (1-18 digits) is required when given")
        return self._call("GET", "/v0/research/webhook", {"delivery": delivery} if delivery else None)

    def delete_webhook(self, receiver_id):
        """Delete an owned receiver configuration and its queued deliveries."""
        if not isinstance(receiver_id, str) or not _RECEIVER.fullmatch(receiver_id):
            raise ExitError(0, "a receiver id (hook- + 24 lowercase hex characters) is required")
        return self._call("DELETE", "/v0/research/webhook", {"id": receiver_id})

    def control_state(self, subject_id, valid_at, known_at, as_of=False):
        """Recorded subjects only (SUBJECTS): who controlled it at valid_at, using only evidence known by known_at."""
        if subject_id not in SUBJECTS:
            raise ExitError(0, "subject_id must be one of " + ", ".join(SUBJECTS))
        q = {"subject_id": subject_id, "valid_at": _instant("valid_at", valid_at), "known_at": _instant("known_at", known_at)}
        return self._call("GET", "/v0/control_as_of" if as_of else "/v0/control_state", q, request_id=True)

    def control_change(self, subject_id, valid_at_from, valid_at_to, known_at):
        if subject_id not in SUBJECTS:
            raise ExitError(0, "subject_id must be one of " + ", ".join(SUBJECTS))
        q = {"subject_id": subject_id, "valid_at_from": _instant("valid_at_from", valid_at_from),
             "valid_at_to": _instant("valid_at_to", valid_at_to), "known_at": _instant("known_at", known_at)}
        return self._call("GET", "/v0/control_change", q, request_id=True)
