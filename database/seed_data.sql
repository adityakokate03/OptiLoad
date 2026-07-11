-- Sample data for OptiLoad
-- Demo user password is "Demo@123" (bcrypt/werkzeug hash below is illustrative;
-- when using run.py the app also auto-creates admin@optiload.dev / Admin@123).

USE optiload_db;

INSERT INTO users (name, email, password_hash, role) VALUES
('Demo User', 'demo@optiload.dev', 'scrypt:32768:8:1$REPLACE_WITH_REAL_HASH', 'user');

SET @demo_user_id = LAST_INSERT_ID();

INSERT INTO containers (user_id, name, length_cm, width_cm, height_cm, max_weight_kg) VALUES
(@demo_user_id, '20ft Standard Dry', 590.00, 235.00, 239.00, 21770.00),
(@demo_user_id, '40ft High Cube', 1203.00, 235.00, 269.00, 26580.00);

SET @container1_id = (SELECT id FROM containers WHERE name = '20ft Standard Dry' AND user_id = @demo_user_id);

INSERT INTO cartons (container_id, label, length_cm, width_cm, height_cm, weight_kg, quantity, allow_rotation) VALUES
(@container1_id, 'Carton Type A', 50.00, 40.00, 30.00, 12.00, 40, TRUE),
(@container1_id, 'Carton Type B', 30.00, 30.00, 30.00, 8.00, 35, TRUE),
(@container1_id, 'Carton Type C', 60.00, 20.00, 25.00, 5.00, 25, TRUE);

-- NOTE: To generate a real password hash for this file, run:
--   python -c "from werkzeug.security import generate_password_hash as g; print(g('Demo@123'))"
-- and paste the output over the placeholder above. Easier alternative: just
-- register through the UI, or log in with the auto-created admin account.
