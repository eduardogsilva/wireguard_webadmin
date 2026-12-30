import json
import uuid

from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from app_gateway.caddy_config_export import apply_caddy_config, caddy_export_pending
from gatekeeper.forms import (
    AuthMethodAllowedDomainForm, AuthMethodAllowedEmailForm, GatekeeperIPAddressForm, GatekeeperUserForm,
    normalize_domain,
)
from gatekeeper.models import (
    EMAIL_AUTH_TYPES, AuthMethod, AuthMethodAllowedDomain, AuthMethodAllowedEmail, GatekeeperGroup,
    GatekeeperIPAddress, GatekeeperUser,
)
from .views_api import _parse_api_datetime, api_doc, validate_api_key

GATEKEEPER_AUTH = "Header token: <ApiKey.token> (the API key must have Manage Gatekeeper enabled)"
EXAMPLE_UUID = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

PERIOD_TYPES = {"enabled": "boolean", "valid_from": "datetime", "valid_to": "datetime"}
TYPE_DESCRIPTIONS = {
    "string": "a string",
    "boolean": "true or false",
    "integer": "an integer or null",
    "datetime": "an ISO 8601 date and time or null",
    "list": "a list of UUIDs",
}


class GatekeeperApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def _error_response(message, status):
    return JsonResponse({"status": "error", "error_message": message}, status=status)


def _parse_uuid(value, name):
    try:
        return uuid.UUID(value)
    except (AttributeError, TypeError, ValueError):
        raise GatekeeperApiError(f"Invalid {name}: it must be a UUID.")


def _find_by_uuid(queryset, value, name, not_found_message):
    found = queryset.filter(uuid=_parse_uuid(value, name)).first()
    if not found:
        raise GatekeeperApiError(f"{not_found_message}: {value}")
    return found


def _find_list_by_uuid(queryset, values, name, not_found_message):
    found = [_find_by_uuid(queryset, value, name, not_found_message) for value in values]
    return list(dict.fromkeys(found))


def _read_payload(request, field_types):
    """Unknown fields are refused, otherwise a typo in valid_to would create an access that never expires."""
    try:
        payload = json.loads(request.body.decode("utf-8")) if request.body else {}
    except ValueError:
        raise GatekeeperApiError("Invalid JSON body.")
    if not isinstance(payload, dict):
        raise GatekeeperApiError("Invalid JSON body.")

    field_types = {"uuid": "string", "apply": "boolean", **field_types}
    unknown_fields = sorted(set(payload) - set(field_types))
    if unknown_fields:
        raise GatekeeperApiError(f"Unknown fields: {', '.join(unknown_fields)}.")

    values = {}
    for name, value in payload.items():
        field_type = field_types[name]
        if field_type == "string":
            valid = isinstance(value, str)
        elif field_type == "boolean":
            valid = isinstance(value, bool)
        elif field_type == "integer":
            valid = value is None or (isinstance(value, int) and not isinstance(value, bool))
        elif field_type == "list":
            valid = isinstance(value, list)
        else:
            parsed = _parse_api_datetime(value)
            valid = value is None or parsed is not None
            value = parsed
        if not valid:
            raise GatekeeperApiError(f"Invalid {name}: it must be {TYPE_DESCRIPTIONS[field_type]}.")
        values[name] = value
    return values


def _require_fields(payload, names):
    missing = [name for name in names if name not in payload]
    if missing:
        raise GatekeeperApiError(f"Missing required fields: {', '.join(missing)}.")


def _get_filters(request, allowed):
    unknown_filters = sorted(set(request.GET) - set(allowed))
    if unknown_filters:
        raise GatekeeperApiError(f"Unknown filters: {', '.join(unknown_filters)}.")
    return request.GET


def _save_entry(form_class, entry, payload, **form_kwargs):
    """Validate with the form of the web interface. Fields that were not sent keep their current values."""
    data = {}
    for name in form_class.Meta.fields:
        data[name] = payload[name] if name in payload else getattr(entry, name)
    for name in ("password", "password_confirm"):
        data[name] = payload.get("password", "")
    form = form_class(data=data, instance=entry, **form_kwargs)
    if not form.is_valid():
        errors = []
        for name, field_errors in form.errors.items():
            prefix = "" if name == "__all__" else f"{name}: "
            errors += [f"{prefix}{error}" for error in field_errors]
        raise GatekeeperApiError(" ".join(errors))
    return form.save()


def _period_data(entry):
    return {
        "enabled": entry.enabled,
        "valid_from": timezone.localtime(entry.valid_from).isoformat() if entry.valid_from else None,
        "valid_to": timezone.localtime(entry.valid_to).isoformat() if entry.valid_to else None,
        "access_status": entry.access_status,
        "created": timezone.localtime(entry.created).isoformat(),
        "updated": timezone.localtime(entry.updated).isoformat(),
    }


def _named_data(entry):
    return {"uuid": str(entry.uuid), "name": entry.name, "display_name": entry.display_name}


def _auth_method_data(auth_method):
    return {**_named_data(auth_method), "auth_type": auth_method.auth_type}


def _user_data(user):
    return {
        "uuid": str(user.uuid),
        "username": user.username,
        "email": user.email,
        "has_password": bool(user.password),
        "has_totp": bool(user.totp_secret),
        "groups": [_named_data(group) for group in user.groups.all()],
        **_period_data(user),
    }


def _email_data(allowed_email):
    return {
        "uuid": str(allowed_email.uuid),
        "email": allowed_email.email,
        "auth_method": _auth_method_data(allowed_email.auth_method),
        **_period_data(allowed_email),
    }


def _domain_data(allowed_domain):
    return {
        "uuid": str(allowed_domain.uuid),
        "domain": allowed_domain.domain,
        "auth_method": _auth_method_data(allowed_domain.auth_method),
        **_period_data(allowed_domain),
    }


def _ip_address_data(ip_address):
    return {
        "uuid": str(ip_address.uuid),
        "address": ip_address.address,
        "prefix_length": ip_address.prefix_length,
        "action": ip_address.action,
        "description": ip_address.description,
        "auth_method": _auth_method_data(ip_address.auth_method),
        **_period_data(ip_address),
    }


def _any_account_warning(auth_methods):
    names = [method.display_name or method.name for method in auth_methods if method.oidc_allow_any_account]
    if not names:
        return ""
    return f"The list of emails and domains is ignored because any account is allowed in: {', '.join(names)}."


def _saved_response(message, results, payload, status=200, warning=""):
    """VPN Portal reads the database. The App Gateway only uses the changes after the configuration is applied."""
    data = {"status": "success", "message": message, **results}
    if warning:
        data["warning"] = warning
    if not settings.CADDY_ENABLED:
        data["gateway"] = {"applied": False, "pending": False}
        return JsonResponse(data, status=status)

    apply = settings.AUTO_APPLY or payload.get("apply", False)
    try:
        if apply:
            apply_caddy_config()
        data["gateway"] = {"applied": apply, "pending": not apply and caddy_export_pending()}
    except Exception as error:
        data.update({
            "status": "error",
            "error_message": f"The changes were saved but could not be applied to the App Gateway: {error}",
            "gateway": {"applied": False, "pending": True},
        })
        del data["message"]
        return JsonResponse(data, status=500)
    return JsonResponse(data, status=status)


def _gatekeeper_response(request, handlers):
    handler = handlers.get(request.method)
    if not handler:
        return _error_response("Method not allowed.", 405)

    api_key, api_error = validate_api_key(request)
    if not api_key:
        return _error_response(api_error, 403)
    if not api_key.manage_gatekeeper:
        return _error_response("This API key is not allowed to manage the Gatekeeper.", 403)

    try:
        return handler(request)
    except GatekeeperApiError as error:
        return _error_response(str(error), error.status)


def _period_params():
    return [
        {"name": "enabled", "in": "json", "type": "boolean", "required": False, "example": True,
         "description": "Defaults to true when creating."},
        {"name": "valid_from", "in": "json", "type": "string", "required": False,
         "example": "2026-01-01T08:00:00-03:00",
         "description": "ISO 8601 date and time. Dates without a timezone use the server timezone. "
                        "Use null to start immediately."},
        {"name": "valid_to", "in": "json", "type": "string", "required": False,
         "example": "2026-01-31T18:00:00-03:00",
         "description": "ISO 8601 date and time. Use null to never expire."},
        {"name": "apply", "in": "json", "type": "boolean", "required": False, "example": True,
         "description": "Applies the configuration of the App Gateway in the same request when it is not applied "
                        "automatically. Other pending changes are applied too."},
    ]


def _returns(key, entry, not_found_message):
    return [
        {"status": 200, "body": {"status": "success", "message": "...", key: [entry],
                                 "gateway": {"applied": True, "pending": False}}},
        {"status": 201, "body": {"status": "success", "message": "...", key: [entry],
                                 "gateway": {"applied": True, "pending": False}}},
        {"status": 400, "body": {"status": "error", "error_message": "Missing required fields: ..."}},
        {"status": 403, "body": {"status": "error",
                                 "error_message": "This API key is not allowed to manage the Gatekeeper."}},
        {"status": 404, "body": {"status": "error", "error_message": not_found_message}},
        {"status": 405, "body": {"status": "error", "error_message": "Method not allowed."}},
        {"status": 500, "body": {"status": "error", "error_message": "The changes were saved but could not be "
                                                                     "applied to the App Gateway: ..."}},
    ]


EXAMPLE_PERIOD = {
    "enabled": True, "valid_from": None, "valid_to": "2026-01-31T18:00:00-03:00", "access_status": "active",
    "created": "2026-01-01T08:00:00-03:00", "updated": "2026-01-01T08:00:00-03:00",
}
EXAMPLE_AUTH_METHOD = {"uuid": EXAMPLE_UUID, "name": "google", "display_name": "Google", "auth_type": "oidc"}


@csrf_exempt
@api_doc(
    summary="List the authentication methods and user groups that can be used in the other Gatekeeper endpoints",
    auth=GATEKEEPER_AUTH,
    methods=["GET"],
    params=[],
    returns=[
        {"status": 200, "body": {
            "status": "success",
            "auth_methods": [EXAMPLE_AUTH_METHOD],
            "groups": [{"uuid": EXAMPLE_UUID, "name": "support", "display_name": "Support"}],
        }},
        {"status": 403, "body": {"status": "error",
                                 "error_message": "This API key is not allowed to manage the Gatekeeper."}},
        {"status": 405, "body": {"status": "error", "error_message": "Method not allowed."}},
    ],
    examples={"list_options": {"method": "GET", "query": {}}},
)
def api_v2_gatekeeper_options(request):
    return _gatekeeper_response(request, {"GET": _list_options})


def _list_options(request):
    _get_filters(request, ())
    return JsonResponse({
        "status": "success",
        "auth_methods": [_auth_method_data(auth_method) for auth_method in AuthMethod.objects.all()],
        "groups": [_named_data(group) for group in GatekeeperGroup.objects.all()],
    })


USER_FIELD_TYPES = {
    "username": "string", "password": "string", "email": "string", "totp_secret": "string", "groups": "list",
    **PERIOD_TYPES,
}


@csrf_exempt
@api_doc(
    summary="List / create / update / delete Gatekeeper users",
    auth=GATEKEEPER_AUTH,
    methods=["GET", "POST", "PUT", "DELETE"],
    params=[
        {"name": "uuid", "in": "json or query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": "Selects the user in GET, PUT and DELETE. PUT and DELETE need uuid or username."},
        {"name": "username", "in": "json or query", "type": "string", "required": False, "example": "maria",
         "description": "Required when creating. It cannot be changed later."},
        {"name": "group", "in": "query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": "GET only. Lists the members of this group."},
        {"name": "password", "in": "json", "type": "string", "required": False, "example": "...",
         "description": "Required when creating. At least 8 characters, with one uppercase letter, one lowercase "
                        "letter and one number. It is never returned."},
        {"name": "groups", "in": "json", "type": "list", "required": False, "example": [EXAMPLE_UUID],
         "description": "UUIDs of the groups. Required when creating. It replaces the current list, and an empty "
                        "list leaves the user without access."},
        {"name": "email", "in": "json", "type": "string", "required": False, "example": "maria@example.com",
         "description": "Contact address. It does not allow the user to sign in with OIDC or Email Code."},
        {"name": "totp_secret", "in": "json", "type": "string", "required": False, "example": "...",
         "description": "Base32 secret with at least 26 characters. An empty string removes it. It is never "
                        "returned."},
        *_period_params(),
    ],
    returns=_returns("users", {
        "uuid": EXAMPLE_UUID, "username": "maria", "email": "maria@example.com", "has_password": True,
        "has_totp": False, "groups": [{"uuid": EXAMPLE_UUID, "name": "support", "display_name": "Support"}],
        **EXAMPLE_PERIOD,
    }, "User not found."),
    examples={
        "find_user": {"method": "GET", "query": {"username": "maria"}},
        "create_user": {"method": "POST", "json": {
            "username": "maria", "password": "<PASSWORD>", "groups": [EXAMPLE_UUID],
            "valid_to": "2026-01-31T18:00:00-03:00",
        }},
        "disable_user": {"method": "PUT", "json": {"username": "maria", "enabled": False}},
        "delete_user": {"method": "DELETE", "json": {"username": "maria"}},
    },
)
def api_v2_gatekeeper_user(request):
    return _gatekeeper_response(request, {
        "GET": _list_users, "POST": _create_user, "PUT": _update_user, "DELETE": _delete_user,
    })


def _list_users(request):
    filters = _get_filters(request, ("uuid", "username", "group"))
    users = GatekeeperUser.objects.prefetch_related("groups")
    if "uuid" in filters:
        users = users.filter(uuid=_parse_uuid(filters["uuid"], "uuid"))
    if "username" in filters:
        users = users.filter(username=filters["username"])
    if "group" in filters:
        users = users.filter(groups__uuid=_parse_uuid(filters["group"], "group"))
    return JsonResponse({"status": "success", "users": [_user_data(user) for user in users]})


def _get_groups(payload):
    return _find_list_by_uuid(GatekeeperGroup.objects, payload["groups"], "group", "Group not found")


def _find_user(payload):
    if "uuid" not in payload and "username" not in payload:
        raise GatekeeperApiError("Inform the uuid or the username.")
    users = GatekeeperUser.objects.all()
    if "uuid" in payload:
        users = users.filter(uuid=_parse_uuid(payload["uuid"], "uuid"))
    user = users.first() if "uuid" in payload else users.filter(username=payload["username"]).first()
    if not user:
        raise GatekeeperApiError("User not found.", status=404)
    # The devices of the VPN Portal belong to the username
    if payload.get("username", user.username) != user.username:
        raise GatekeeperApiError("The username cannot be changed.")
    return user


def _create_user(request):
    payload = _read_payload(request, USER_FIELD_TYPES)
    _refuse_uuid(payload)
    _require_fields(payload, ("username", "password", "groups"))
    groups = _get_groups(payload)
    with transaction.atomic():
        user = _save_entry(GatekeeperUserForm, GatekeeperUser(), payload, totp_pin_required=False)
        user.groups.set(groups)
    return _saved_response("User created successfully.", {"users": [_user_data(user)]}, payload, status=201)


def _update_user(request):
    payload = _read_payload(request, USER_FIELD_TYPES)
    if payload.get("password") == "":
        raise GatekeeperApiError("The password cannot be empty. Leave it out to keep the current one.")
    user = _find_user(payload)
    groups = _get_groups(payload) if "groups" in payload else None
    with transaction.atomic():
        user = _save_entry(GatekeeperUserForm, user, payload, totp_pin_required=False)
        if groups is not None:
            user.groups.set(groups)
    return _saved_response("User updated successfully.", {"users": [_user_data(user)]}, payload)


def _delete_user(request):
    payload = _read_payload(request, {"username": "string"})
    user = _find_user(payload)
    data = _user_data(user)
    user.delete()
    return _saved_response("User deleted successfully.", {"users": [data]}, payload)


def _refuse_uuid(payload):
    if "uuid" in payload:
        raise GatekeeperApiError("The uuid cannot be informed when creating.")


def _get_auth_methods(payload):
    auth_methods = _find_list_by_uuid(
        AuthMethod.objects, payload["auth_methods"], "auth_methods", "Authentication method not found"
    )
    if not auth_methods:
        raise GatekeeperApiError("Inform at least one authentication method in auth_methods.")
    for auth_method in auth_methods:
        if auth_method.auth_type not in EMAIL_AUTH_TYPES:
            raise GatekeeperApiError(
                f"The authentication method {auth_method.uuid} does not use the list of emails and domains."
            )
    return auth_methods


class AllowedIdentityEndpoint:
    """Emails and domains only differ in the name of the value and in how it is written."""

    def __init__(self, model, form_class, field, results_key, label, normalize, serialize):
        self.model = model
        self.form_class = form_class
        self.field = field
        self.results_key = results_key
        self.label = label
        self.normalize = normalize
        self.serialize = serialize

    def respond(self, request):
        return _gatekeeper_response(request, {
            "GET": self.list_entries, "POST": self.create_entries, "PUT": self.update_entries,
            "DELETE": self.delete_entries,
        })

    def _filter_value(self, value):
        return {f"{self.field}__iexact": self.normalize(value)}

    def _results(self, entries):
        return {self.results_key: [self.serialize(entry) for entry in entries]}

    def _find_entries(self, payload):
        """One entry by uuid, or the entries of the value in each one of the informed methods."""
        entries = self.model.objects.select_related("auth_method")
        if "uuid" in payload:
            if self.field in payload or "auth_methods" in payload:
                raise GatekeeperApiError(f"Inform either the uuid or {self.field} and auth_methods.")
            found = list(entries.filter(uuid=_parse_uuid(payload["uuid"], "uuid")))
        else:
            _require_fields(payload, (self.field, "auth_methods"))
            auth_methods = _get_auth_methods(payload)
            found = list(entries.filter(auth_method__in=auth_methods, **self._filter_value(payload[self.field])))
            if {entry.auth_method_id for entry in found} != {auth_method.pk for auth_method in auth_methods}:
                found = []
        if not found:
            raise GatekeeperApiError(f"{self.label} not found.", status=404)
        return found

    def list_entries(self, request):
        filters = _get_filters(request, ("uuid", self.field, "auth_method"))
        entries = self.model.objects.select_related("auth_method").order_by(self.field, "auth_method__name")
        if "uuid" in filters:
            entries = entries.filter(uuid=_parse_uuid(filters["uuid"], "uuid"))
        if self.field in filters:
            entries = entries.filter(**self._filter_value(filters[self.field]))
        if "auth_method" in filters:
            entries = entries.filter(auth_method__uuid=_parse_uuid(filters["auth_method"], "auth_method"))
        return JsonResponse({"status": "success", **self._results(entries)})

    def create_entries(self, request):
        payload = _read_payload(request, {self.field: "string", "auth_methods": "list", **PERIOD_TYPES})
        _refuse_uuid(payload)
        _require_fields(payload, (self.field, "auth_methods"))
        auth_methods = _get_auth_methods(payload)
        entries = []
        with transaction.atomic():
            for auth_method in auth_methods:
                existing = self.model.objects.filter(auth_method=auth_method, **self._filter_value(payload[self.field]))
                if existing.exists():
                    raise GatekeeperApiError(
                        f"{self.label} already exists in the authentication method {auth_method.uuid}."
                    )
                entries.append(_save_entry(
                    self.form_class, self.model(), {**payload, "auth_method": auth_method.pk}
                ))
        return _saved_response(
            f"{self.label} created successfully.", self._results(entries), payload, status=201,
            warning=_any_account_warning(auth_methods),
        )

    def update_entries(self, request):
        payload = _read_payload(request, {self.field: "string", "auth_methods": "list", **PERIOD_TYPES})
        changes = {name: payload[name] for name in PERIOD_TYPES if name in payload}
        entries = []
        with transaction.atomic():
            for entry in self._find_entries(payload):
                entries.append(_save_entry(
                    self.form_class, entry, {**changes, "auth_method": entry.auth_method_id}
                ))
        return _saved_response(
            f"{self.label} updated successfully.", self._results(entries), payload,
            warning=_any_account_warning([entry.auth_method for entry in entries]),
        )

    def delete_entries(self, request):
        payload = _read_payload(request, {self.field: "string", "auth_methods": "list"})
        entries = self._find_entries(payload)
        results = self._results(entries)
        with transaction.atomic():
            for entry in entries:
                entry.delete()
        return _saved_response(f"{self.label} deleted successfully.", results, payload)


def _allowed_identity_params(field, example, description):
    return [
        {"name": "uuid", "in": "json or query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": f"Selects one entry in GET, PUT and DELETE, instead of {field} and auth_methods."},
        {"name": field, "in": "json or query", "type": "string", "required": False, "example": example,
         "description": f"Required when creating. {description} It cannot be changed later."},
        {"name": "auth_methods", "in": "json", "type": "list", "required": False, "example": [EXAMPLE_UUID],
         "description": "UUIDs of OIDC or Email Code methods. Required when creating. Each method has its own entry, "
                        "and PUT and DELETE change the entries of all the informed methods."},
        {"name": "auth_method", "in": "query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": "GET only. Lists the entries of this method."},
        *_period_params(),
    ]


def _allowed_identity_examples(field, example):
    selector = {field: example, "auth_methods": [EXAMPLE_UUID]}
    return {
        f"find_{field}": {"method": "GET", "query": {field: example}},
        f"create_{field}": {"method": "POST", "json": {**selector, "valid_to": "2026-01-31T18:00:00-03:00"}},
        f"disable_{field}": {"method": "PUT", "json": {**selector, "enabled": False}},
        f"delete_{field}": {"method": "DELETE", "json": {"uuid": EXAMPLE_UUID}},
    }


email_endpoint = AllowedIdentityEndpoint(
    AuthMethodAllowedEmail, AuthMethodAllowedEmailForm, "email", "emails", "Email",
    normalize=str.strip, serialize=_email_data,
)
domain_endpoint = AllowedIdentityEndpoint(
    AuthMethodAllowedDomain, AuthMethodAllowedDomainForm, "domain", "domains", "Domain",
    normalize=normalize_domain, serialize=_domain_data,
)


@csrf_exempt
@api_doc(
    summary="List / create / update / delete the emails allowed to sign in with OIDC or Email Code",
    auth=GATEKEEPER_AUTH,
    methods=["GET", "POST", "PUT", "DELETE"],
    params=_allowed_identity_params(
        "email", "maria@example.com", "The settings of an email take precedence over the ones of its domain."
    ),
    returns=_returns("emails", {
        "uuid": EXAMPLE_UUID, "email": "maria@example.com", "auth_method": EXAMPLE_AUTH_METHOD, **EXAMPLE_PERIOD,
    }, "Email not found."),
    examples=_allowed_identity_examples("email", "maria@example.com"),
)
def api_v2_gatekeeper_email(request):
    return email_endpoint.respond(request)


@csrf_exempt
@api_doc(
    summary="List / create / update / delete the domains allowed to sign in with OIDC or Email Code",
    auth=GATEKEEPER_AUTH,
    methods=["GET", "POST", "PUT", "DELETE"],
    params=_allowed_identity_params("domain", "example.com", "Subdomains are not included."),
    returns=_returns("domains", {
        "uuid": EXAMPLE_UUID, "domain": "example.com", "auth_method": EXAMPLE_AUTH_METHOD, **EXAMPLE_PERIOD,
    }, "Domain not found."),
    examples=_allowed_identity_examples("domain", "example.com"),
)
def api_v2_gatekeeper_domain(request):
    return domain_endpoint.respond(request)


IP_SELECTOR_TYPES = {"address": "string", "prefix_length": "integer", "auth_method": "string"}
IP_FIELD_TYPES = {**IP_SELECTOR_TYPES, "action": "string", "description": "string", **PERIOD_TYPES}


@csrf_exempt
@api_doc(
    summary="List / create / update / delete the IP addresses and networks of an IP Address List",
    auth=GATEKEEPER_AUTH,
    methods=["GET", "POST", "PUT", "DELETE"],
    params=[
        {"name": "uuid", "in": "json or query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": "Selects one entry in GET, PUT and DELETE, instead of address, prefix_length and "
                        "auth_method."},
        {"name": "address", "in": "json or query", "type": "string", "required": False, "example": "203.0.113.0",
         "description": "IPv4 or IPv6. Required when creating. It cannot be changed later."},
        {"name": "prefix_length", "in": "json", "type": "integer", "required": False, "example": 24,
         "description": "Leave it out or use null for a single address. It cannot be changed later."},
        {"name": "auth_method", "in": "json or query", "type": "string", "required": False, "example": EXAMPLE_UUID,
         "description": "UUID of an IP Address List method. Required when creating. It cannot be changed later."},
        {"name": "action", "in": "json", "type": "string", "required": False, "example": "allow",
         "description": "allow or deny. Required when creating. When rules overlap, the most specific network "
                        "applies."},
        {"name": "description", "in": "json", "type": "string", "required": False, "example": "Main office"},
        *_period_params(),
    ],
    returns=_returns("ip_addresses", {
        "uuid": EXAMPLE_UUID, "address": "203.0.113.0", "prefix_length": 24, "action": "allow",
        "description": "Main office",
        "auth_method": {"uuid": EXAMPLE_UUID, "name": "offices", "display_name": "Offices",
                        "auth_type": "ip_address"},
        **EXAMPLE_PERIOD,
    }, "IP address not found."),
    examples={
        "find_ip_address": {"method": "GET", "query": {"address": "203.0.113.0"}},
        "create_ip_address": {"method": "POST", "json": {
            "address": "203.0.113.0", "prefix_length": 24, "auth_method": EXAMPLE_UUID, "action": "allow",
            "description": "Main office",
        }},
        "disable_ip_address": {"method": "PUT", "json": {"uuid": EXAMPLE_UUID, "enabled": False}},
        "delete_ip_address": {"method": "DELETE", "json": {"uuid": EXAMPLE_UUID}},
    },
)
def api_v2_gatekeeper_ip(request):
    return _gatekeeper_response(request, {
        "GET": _list_ip_addresses, "POST": _create_ip_address, "PUT": _update_ip_address,
        "DELETE": _delete_ip_address,
    })


def _list_ip_addresses(request):
    filters = _get_filters(request, ("uuid", "address", "auth_method"))
    ip_addresses = GatekeeperIPAddress.objects.select_related("auth_method")
    if "uuid" in filters:
        ip_addresses = ip_addresses.filter(uuid=_parse_uuid(filters["uuid"], "uuid"))
    if "address" in filters:
        ip_addresses = ip_addresses.filter(address=filters["address"].strip())
    if "auth_method" in filters:
        ip_addresses = ip_addresses.filter(auth_method__uuid=_parse_uuid(filters["auth_method"], "auth_method"))
    return JsonResponse({
        "status": "success", "ip_addresses": [_ip_address_data(ip_address) for ip_address in ip_addresses],
    })


def _get_ip_auth_method(payload):
    auth_method = _find_by_uuid(
        AuthMethod.objects, payload["auth_method"], "auth_method", "Authentication method not found"
    )
    if auth_method.auth_type != "ip_address":
        raise GatekeeperApiError(f"The authentication method {auth_method.uuid} is not an IP Address List.")
    return auth_method


def _filter_ip_addresses(payload, auth_method):
    return GatekeeperIPAddress.objects.select_related("auth_method").filter(
        auth_method=auth_method, address=payload["address"].strip(), prefix_length=payload.get("prefix_length")
    )


def _find_ip_addresses(payload):
    if "uuid" in payload:
        if any(name in payload for name in IP_SELECTOR_TYPES):
            raise GatekeeperApiError("Inform either the uuid or address, prefix_length and auth_method.")
        found = GatekeeperIPAddress.objects.select_related("auth_method").filter(
            uuid=_parse_uuid(payload["uuid"], "uuid")
        )
    else:
        _require_fields(payload, ("address", "auth_method"))
        found = _filter_ip_addresses(payload, _get_ip_auth_method(payload))
    # The web interface accepts the same single address more than once
    found = list(found)
    if not found:
        raise GatekeeperApiError("IP address not found.", status=404)
    return found


def _create_ip_address(request):
    payload = _read_payload(request, IP_FIELD_TYPES)
    _refuse_uuid(payload)
    _require_fields(payload, ("address", "auth_method", "action"))
    auth_method = _get_ip_auth_method(payload)
    if _filter_ip_addresses(payload, auth_method).exists():
        raise GatekeeperApiError(f"IP address already exists in the authentication method {auth_method.uuid}.")
    ip_address = _save_entry(
        GatekeeperIPAddressForm, GatekeeperIPAddress(), {**payload, "auth_method": auth_method.pk}
    )
    return _saved_response(
        "IP address created successfully.", {"ip_addresses": [_ip_address_data(ip_address)]}, payload, status=201
    )


def _update_ip_address(request):
    payload = _read_payload(request, IP_FIELD_TYPES)
    changes = {name: value for name, value in payload.items() if name not in IP_SELECTOR_TYPES}
    ip_addresses = []
    with transaction.atomic():
        for ip_address in _find_ip_addresses(payload):
            ip_addresses.append(_save_entry(
                GatekeeperIPAddressForm, ip_address, {**changes, "auth_method": ip_address.auth_method_id}
            ))
    results = {"ip_addresses": [_ip_address_data(ip_address) for ip_address in ip_addresses]}
    return _saved_response("IP address updated successfully.", results, payload)


def _delete_ip_address(request):
    payload = _read_payload(request, IP_SELECTOR_TYPES)
    ip_addresses = _find_ip_addresses(payload)
    results = {"ip_addresses": [_ip_address_data(ip_address) for ip_address in ip_addresses]}
    with transaction.atomic():
        for ip_address in ip_addresses:
            ip_address.delete()
    return _saved_response("IP address deleted successfully.", results, payload)
