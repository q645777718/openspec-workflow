package com.example.orders.repo;

import com.example.orders.domain.OrderRecord;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public class OrderRepository {

    private static final RowMapper<OrderRecord> ROW = (rs, i) -> new OrderRecord(
            rs.getString("order_id"), rs.getString("tenant_id"),
            rs.getString("status"), rs.getInt("version"));

    private final JdbcTemplate jdbc;

    public OrderRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** 行锁保证同一订单的状态转换串行，避免多消费者并发覆盖。 */
    public OrderRecord findForUpdate(String orderId) {
        List<OrderRecord> rows = jdbc.query(
                "SELECT order_id, tenant_id, status, version FROM orders WHERE order_id = ? FOR UPDATE",
                ROW, orderId);
        return rows.isEmpty() ? null : rows.get(0);
    }

    public OrderRecord find(String orderId) {
        List<OrderRecord> rows = jdbc.query(
                "SELECT order_id, tenant_id, status, version FROM orders WHERE order_id = ?",
                ROW, orderId);
        return rows.isEmpty() ? null : rows.get(0);
    }

    public int updateStatus(String orderId, String status, int version) {
        return jdbc.update("UPDATE orders SET status = ?, version = ?, updated_at = CURRENT_TIMESTAMP "
                + "WHERE order_id = ?", status, version, orderId);
    }

    public void insert(String orderId, String tenantId, String status, int version) {
        jdbc.update("INSERT INTO orders(order_id, tenant_id, status, version, updated_at) "
                + "VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)", orderId, tenantId, status, version);
    }
}
