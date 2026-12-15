-- The six tables of the courier company's operations database, as exported each night.
-- No keys are declared: the export carries none. Lab 1.1 finds the grain of each table.
CREATE TABLE hubs (hub_id VARCHAR, name_en VARCHAR, name_ar VARCHAR, city VARCHAR, region VARCHAR);
CREATE TABLE routes (route_id VARCHAR, hub_id VARCHAR, district_ar VARCHAR, distance_km DOUBLE);
CREATE TABLE couriers (courier_id VARCHAR, hub_id VARCHAR, name VARCHAR, vehicle VARCHAR, valid_from DATE, valid_to DATE);
CREATE TABLE customers (customer_id VARCHAR, name_ar VARCHAR, phone VARCHAR, city VARCHAR, district_ar VARCHAR, address_ar VARCHAR);
CREATE TABLE shipments (shipment_id VARCHAR, customer_id VARCHAR, origin_hub VARCHAR, dest_hub VARCHAR, route_id VARCHAR,
  created_at TIMESTAMP, service VARCHAR, promised_date DATE, weight_kg DECIMAL(6,2), fee_sar DECIMAL(9,2),
  payment VARCHAR, cod_amount_sar DECIMAL(9,2), status VARCHAR);
CREATE TABLE delivery_attempts (attempt_id INTEGER, shipment_id VARCHAR, courier_id VARCHAR, attempt_no INTEGER,
  attempted_at TIMESTAMP, outcome VARCHAR, failure_reason VARCHAR);
