package com.example.orders.repo;

import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class ProcessedEventRepository {

    private final JdbcTemplate jdbc;

    public ProcessedEventRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public boolean exists(String eventId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM processed_events WHERE event_id = ?", Integer.class, eventId);
        return n != null && n > 0;
    }

    /** 主键冲突即重复；调用方据此判 DUPLICATE。 */
    public boolean tryInsert(String eventId, String orderId) {
        try {
            jdbc.update("INSERT INTO processed_events(event_id, order_id, processed_at) "
                    + "VALUES (?, ?, CURRENT_TIMESTAMP)", eventId, orderId);
            return true;
        } catch (DuplicateKeyException e) {
            return false;
        }
    }

    public int countForOrder(String orderId) {
        Integer n = jdbc.queryForObject(
                "SELECT COUNT(*) FROM processed_events WHERE order_id = ?", Integer.class, orderId);
        return n == null ? 0 : n;
    }
}
