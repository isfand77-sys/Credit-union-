-- Создание первого Super Admin пользователя
-- Этот скрипт создает супер админа для управления системой

-- Сначала создаем системную организацию для супер админа
INSERT INTO organizations (name, description, email, status, created_at, updated_at)
VALUES (
    'System Administration',
    'Default system administration organization',
    'admin@system.local',
    'active',
    NOW(),
    NOW()
) ON CONFLICT DO NOTHING;

-- Получаем ID созданной организации
-- Создаем супер админа
-- Пароль: superadmin123 (замените на свой)
INSERT INTO users (
    username, 
    email, 
    password_hash, 
    full_name, 
    role, 
    status, 
    org_id, 
    created_at, 
    updated_at
)
VALUES (
    'superadmin',
    'superadmin@system.local',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/7QjK9K2', -- хеш для пароля 'superadmin123'
    'Super Administrator',
    'super_admin',
    'active',
    (SELECT org_id FROM organizations WHERE name = 'System Administration'),
    NOW(),
    NOW()
) ON CONFLICT (email) DO NOTHING;

-- Проверяем, что пользователь создан
SELECT 
    u.user_id,
    u.username,
    u.email,
    u.full_name,
    u.role,
    u.status,
    o.name as organization_name
FROM users u
JOIN organizations o ON u.org_id = o.org_id
WHERE u.role = 'super_admin';



