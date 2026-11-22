"""Step 4.2: Request-level Tenant Resolution & Dynamic Branding Context."""
from flask import g, redirect, request, session, url_for

DEFAULT_INSTITUTE = {
    "id": 1,
    "slug": "eli-biskra",
    "custom_domain": None,
    "name": "ELI Institute Biskra",
    "city": "Biskra",
    "headmaster_name": "MOHAMED RAMI DAHNOUN",
    "default_rc_number": "07 / 00 1266644 A 22",
    "primary_color": "#28104f",
    "accent_color": "#ffde00",
    "logo_path": "",
    "cert_bg_path": "",
    "plan_tier": "enterprise",
    "is_active": 1,
}


def get_current_institute_id() -> int:
    """Return active tenant ID safely inside or outside a Flask request context."""
    try:
        inst = getattr(g, "institute", None)
        if inst and inst.get("id"):
            return int(inst["id"])
    except RuntimeError:
        pass
    return 1


def get_current_institute() -> dict:
    """Return active tenant dictionary safely inside or outside a Flask request context."""
    try:
        inst = getattr(g, "institute", None)
        if inst:
            return inst
    except RuntimeError:
        pass
    return dict(DEFAULT_INSTITUTE)


def _lookup_institute(conn, *, inst_id=None, slug=None, custom_domain=None):
    row = None
    if inst_id:
        row = conn.execute(
            "SELECT * FROM institutes WHERE id = ? AND is_active = 1", (int(inst_id),)
        ).fetchone()
    elif custom_domain:
        row = conn.execute(
            "SELECT * FROM institutes WHERE LOWER(custom_domain) = ? AND is_active = 1",
            (custom_domain.lower(),),
        ).fetchone()
    elif slug:
        row = conn.execute(
            "SELECT * FROM institutes WHERE LOWER(slug) = ? AND is_active = 1",
            (slug.lower(),),
        ).fetchone()
    return dict(row) if row else None


def init_tenant_middleware(app, get_db_fn) -> None:
    """Register before_request tenant resolver, template context processor, and switcher."""

    @app.before_request
    def _resolve_active_institute():
        if request.endpoint == "static":
            return None

        host = (request.host or "").split(":")[0].strip().lower()
        query_slug = (request.args.get("institute") or "").strip().lower()

        resolved = None
        try:
            with get_db_fn() as conn:
                # 1. Explicit ?institute=<slug> override
                if query_slug:
                    resolved = _lookup_institute(conn, slug=query_slug)
                    if resolved:
                        session["active_institute_id"] = resolved["id"]

                # 2. Custom domain match (e.g., placement.school.dz)
                if not resolved and host and host not in {"127.0.0.1", "localhost"} and not host.endswith(".onrender.com"):
                    resolved = _lookup_institute(conn, custom_domain=host)

                # 3. Subdomain match (<slug>.eliplacement.dz)
                if not resolved and host.count(".") >= 2 and not host.endswith(".onrender.com"):
                    sub_slug = host.split(".")[0]
                    if sub_slug not in {"www", "app", "api"}:
                        resolved = _lookup_institute(conn, slug=sub_slug)

                # 4. Authenticated session or explicit session switcher
                if not resolved:
                    sess_id = (
                        session.get("admin_institute_id")
                        or session.get("student_institute_id")
                        or session.get("active_institute_id")
                    )
                    if sess_id:
                        resolved = _lookup_institute(conn, inst_id=sess_id)

                # 5. Fallback to Tenant #1 (ELI Institute Biskra)
                if not resolved:
                    resolved = _lookup_institute(conn, inst_id=1)
        except Exception:
            resolved = None

        g.institute = resolved or dict(DEFAULT_INSTITUTE)
        return None

    @app.context_processor
    def _inject_institute_context():
        inst = get_current_institute()
        return {
            "current_institute": inst,
            "current_institute_id": inst["id"],
        }

    @app.route("/i/<slug>")
    def switch_institute_by_slug(slug):
        with get_db_fn() as conn:
            inst = _lookup_institute(conn, slug=slug.strip())
        if inst:
            session["active_institute_id"] = inst["id"]
        else:
            session.pop("active_institute_id", None)
        return redirect(url_for("index") if "index" in app.view_functions else "/")
