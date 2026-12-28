-- Permission modul Portfolio dan Partnership.

BEGIN;

INSERT INTO permissions (id, code, name, description)
VALUES
    (gen_random_uuid(), 'portfolio.view', 'View Portfolio',
     'Melihat portofolio, master data portofolio, dan mengunduh file project.'),
    (gen_random_uuid(), 'portfolio.manage', 'Manage Portfolio',
     'Menambah, mengubah, menghapus project, perspektifnya, file project, serta master data portofolio.'),
    (gen_random_uuid(), 'financial.view', 'View Financial Data',
     'Melihat angka keuangan project: nilai kontrak, carry over, revenue, COGS, biaya operasional, net profit.'),
    (gen_random_uuid(), 'partnership.view', 'View Partnership',
     'Melihat daftar dan detail partnership.'),
    (gen_random_uuid(), 'partnership.manage', 'Manage Partnership',
     'Menambah, mengubah, dan menghapus data partnership.'),
    (gen_random_uuid(), 'activity.view', 'View recent activity', 'Melihat riwayat aktivitas pengguna pada modul Portfolio dan Partnership.')
ON CONFLICT (code) DO UPDATE SET
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    updated_at = NOW();

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM (
    VALUES
        ('SUPER_ADMIN',                    'portfolio.view'),
        ('COMMERCIAL_PARTNERSHIP_OFFICER', 'portfolio.view'),
        ('ENGINEER_PROJECT_LEAD',          'portfolio.view'),
        ('SUPER_ADMIN',                    'portfolio.manage'),
        ('ENGINEER_PROJECT_LEAD',          'portfolio.manage'),
        ('SUPER_ADMIN',                    'financial.view'),
        ('COMMERCIAL_PARTNERSHIP_OFFICER', 'financial.view'),
        ('SUPER_ADMIN',                    'activity.view')
) AS mapping (role_code, permission_code)
JOIN roles r ON r.code = mapping.role_code
JOIN permissions p ON p.code = mapping.permission_code
ON CONFLICT (role_id, permission_id) DO NOTHING;

COMMIT;
