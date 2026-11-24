package com.example.orders.repo;

import com.example.orders.domain.OrderEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class AuditRepository {

    private final JdbcTemplate jdbc;

    public AuditRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void applied(OrderEvent e) {
        jdbc.update("INSERT INTO audit(order_id, action, detail, created_at) "
                        + "VALUES (?, 'applied', ?, CURRENT_TIMESTAMP)",
                e.orderId(), e.eventId() + ":" + e.status() + ":v" + e.version());
    }

    public void rejected(OrderEvent e, String reason) {
        jdbc.update("INSERT INTO audit(order_id, action, detail, created_at) "
                        + "VALUES (?, 'rejected', ?, CURRENT_TIMESTAMP)",
                e.orderId(), reason + ":" + e.eventId());
    }

    public int countApplied(String orderId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM audit WHERE order_id = ? AND action = 'applied'",
                Integer.class, orderId);
        return n == null ? 0 : n;
    }

    public int countRejected(String orderId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM audit WHERE order_id = ? AND action = 'rejected'",
                Integer.class, orderId);
        return n == null ? 0 : n;
    }
}
