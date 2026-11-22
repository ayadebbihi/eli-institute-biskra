"""Step 4.1: Multi-Institute SaaS Schema & Tenant Isolation Migration.

- Creates the root `institutes` table and seeds `id = 1` (ELI Institute Biskra).
- Adds `institute_id INTEGER NOT NULL DEFAULT 1` + index to all 53 tenant tables.
- Upgrades global UNIQUE constraints to tenant-scoped composite UNIQUE indexes
  on PostgreSQL (dropping legacy global unique constraints) and adds composite
  indexes on SQLite.
"""
from datetime import datetime

TENANT_TABLES = [
    "admin_account",
    "admin_login_attempts",
    "admin_notifications",
    "announcements",
    "anti_bot_attempts",
    "app_metadata",
    "campaign_settings",
    "certificate_requests",
    "certificate_template_settings",
    "chargily_settings",
    "chargily_transactions",
    "contact_faqs",
    "contact_inquiries",
    "contact_settings",
    "course_bookings",
    "course_category_resources",
    "course_chapters",
    "course_lessons",
    "course_page_cards",
    "course_reviews",
    "course_schedules",
    "custom_email_campaigns",
    "email_logs",
    "email_settings",
    "events_page_settings",
    "footer_program_options",
    "homepage_blocks",
    "journey_option_cards",
    "legal_pages_settings",
    "listening_audio_bank",
    "listening_script_bank",
    "managed_courses",
    "notification_templates",
    "online_course_registrations",
    "pending_students",
    "placement_age_groups",
    "placement_level_thresholds",
    "push_notification_settings",
    "question_bank",
    "question_points",
    "results",
    "schedule_waiting_list",
    "search_quick_options",
    "site_pages_settings",
    "speaking_settings",
    "student_accounts",
    "student_lesson_progress",
    "student_messages",
    "study_sessions",
    "teacher_accounts",
    "teacher_admin_messages",
    "teacher_portal_settings",
    "world_of_eli_subscribers",
]

TENANT_COMPOSITE_UNIQUES = {
    "app_metadata": ["institute_id", "key"],
    "course_page_cards": ["institute_id", "card_key"],
    "journey_option_cards": ["institute_id", "card_key"],
    "listening_audio_bank": ["institute_id", "category", "position"],
    "listening_script_bank": ["institute_id", "category", "position"],
    "notification_templates": ["institute_id", "event_key"],
    "placement_age_groups": ["institute_id", "category"],
    "placement_level_thresholds": ["institute_id", "category", "level_code"],
    "question_bank": ["institute_id", "category", "position"],
    "question_points": ["institute_id", "category", "question_text"],
    "speaking_settings": ["institute_id", "category"],
    "student_accounts": ["institute_id", "email"],
    "study_sessions": ["institute_id", "session_name"],
    "teacher_accounts": ["institute_id", "username"],
}


def ensure_multi_tenant_schema(conn, is_pg: bool = False) -> None:
    """Idempotently provision `institutes`, backfill `institute_id = 1`, and scope unique indexes."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Create root institutes table
    conn.execute(
        """CREATE TABLE IF NOT EXISTS institutes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT NOT NULL UNIQUE,
            custom_domain TEXT UNIQUE,
            name TEXT NOT NULL,
            city TEXT NOT NULL DEFAULT 'Biskra',
            headmaster_name TEXT NOT NULL DEFAULT 'MOHAMED RAMI DAHNOUN',
            default_rc_number TEXT NOT NULL DEFAULT '07 / 00 1266644 A 22',
            primary_color TEXT NOT NULL DEFAULT '#28104f',
            accent_color TEXT NOT NULL DEFAULT '#ffde00',
            logo_path TEXT NOT NULL DEFAULT '',
            cert_bg_path TEXT NOT NULL DEFAULT '',
            plan_tier TEXT NOT NULL DEFAULT 'enterprise',
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )"""
    )

    # 2. Seed Tenant #1 (ELI Institute Biskra) if missing
    existing_default = conn.execute("SELECT id FROM institutes WHERE id = 1").fetchone()
    if not existing_default:
        conn.execute(
            """INSERT INTO institutes
               (id, slug, custom_domain, name, city, headmaster_name, default_rc_number,
                primary_color, accent_color, plan_tier, is_active, created_at)
               VALUES (1, 'eli-biskra', NULL, 'ELI Institute Biskra', 'Biskra',
                       'MOHAMED RAMI DAHNOUN', '07 / 00 1266644 A 22',
                       '#28104f', '#ffde00', 'enterprise', 1, ?)""",
            (now_str,),
        )

    # 3. Add institute_id column + index to every tenant table
    for tbl in TENANT_TABLES:
        cols = {row[1] for row in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}
        if not cols:
            continue
        if "institute_id" not in cols:
            conn.execute(
                f"ALTER TABLE {tbl} ADD COLUMN institute_id INTEGER NOT NULL DEFAULT 1"
            )
        conn.execute(
            f"CREATE INDEX IF NOT EXISTS idx_{tbl}_institute_id ON {tbl}(institute_id)"
        )

    # 4. Upgrade global UNIQUE constraints to tenant-scoped composite UNIQUE indexes
    if is_pg:
        # Drop legacy single-tenant unique constraints on PostgreSQL so multiple tenants can share keys/emails
        legacy_rows = conn.execute(
            """SELECT tc.table_name, tc.constraint_name
               FROM information_schema.table_constraints tc
               WHERE tc.table_schema = 'public'
                 AND tc.constraint_type = 'UNIQUE'"""
        ).fetchall()
        for r in legacy_rows:
            t_name = r[0]
            c_name = r[1]
            if t_name in TENANT_COMPOSITE_UNIQUES and not c_name.startswith("uq_tenant_"):
                conn.execute(f'ALTER TABLE "{t_name}" DROP CONSTRAINT IF EXISTS "{c_name}"')

        for tbl, u_cols in TENANT_COMPOSITE_UNIQUES.items():
            idx_name = f"uq_tenant_{tbl}_{'_'.join(u_cols)}"
            cols_sql = ", ".join(f'"{c}"' for c in u_cols)
            conn.execute(
                f'CREATE UNIQUE INDEX IF NOT EXISTS "{idx_name}" ON "{tbl}" ({cols_sql})'
            )
    else:
        # On SQLite, create non-conflicting composite indexes for fast tenant-scoped lookups
        for tbl, u_cols in TENANT_COMPOSITE_UNIQUES.items():
            idx_name = f"idx_tenant_{tbl}_{'_'.join(u_cols)}"
            cols_sql = ", ".join(u_cols)
            conn.execute(
                f"CREATE INDEX IF NOT EXISTS {idx_name} ON {tbl} ({cols_sql})"
            )

    if is_pg:
        apply_postgres_rls_policies(conn)

    conn.commit()


def apply_postgres_rls_policies(conn) -> None:
    """Enforce PostgreSQL Row-Level Security and dynamic institute_id defaults across all 53 tenant tables."""
    tenant_expr = "COALESCE(NULLIF(current_setting('app.current_institute_id', true), '')::int, 1)"
    for tbl in TENANT_TABLES:
        # Ensure new rows inserted without explicit institute_id inherit the active session tenant ID
        conn.execute(
            f'ALTER TABLE "{tbl}" ALTER COLUMN institute_id SET DEFAULT ({tenant_expr})'
        )
        # Enable and force Row-Level Security so queries never cross tenant boundaries
        conn.execute(f'ALTER TABLE "{tbl}" ENABLE ROW LEVEL SECURITY')
        conn.execute(f'ALTER TABLE "{tbl}" FORCE ROW LEVEL SECURITY')
        policy_name = f"rls_tenant_isolation_{tbl}"
        conn.execute(f'DROP POLICY IF EXISTS "{policy_name}" ON "{tbl}"')
        conn.execute(
            f'CREATE POLICY "{policy_name}" ON "{tbl}" '
            f'USING (institute_id = {tenant_expr}) '
            f'WITH CHECK (institute_id = {tenant_expr})'
        )
    conn.commit()
