require_relative "../lib/coldbox_transit_log"

r1 = ColdboxTransitLog.audit_readings([3.5, 4.1, 5.2, 6.0], interval_minutes: 30)
raise "Expected PASS" unless r1[:verdict] == "PASS"

r2 = ColdboxTransitLog.audit_readings([4.2, 5.1, 9.2, 5.4], interval_minutes: 30)
raise "Expected WARN" unless r2[:verdict] == "WARN" && r2[:excursion_minutes] == 30

b = ColdboxTransitLog.bulk_estimate(5, 150.0)
raise "Expected 637.5" unless b[:net_total_usd] == 637.5 && b[:qualifies_local_delivery]
puts "ruby tests passed"
