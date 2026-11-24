package com.example.orders.repo;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class DeliveryLogRepository {

    private final JdbcTemplate jdbc;

    public DeliveryLogRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** Records every delivery attempt (including duplicates) before applying. */
    public void record(String eventId, String orderId) {
        jdbc.update("INSERT INTO delivery_log(event_id, order_id, received_at) "
                + "VALUES (?, ?, CURRENT_TIMESTAMP)", eventId, orderId);
    }

    public int countForOrder(String orderId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM delivery_log WHERE order_id = ?", Integer.class, orderId);
        return n == null ? 0 : n;
    }
}
