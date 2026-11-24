package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.OrderRepository;
import com.example.orders.repo.ProcessedEventRepository;
import com.example.orders.service.ApplyResult;
import com.example.orders.service.OrderStatusService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;

import static org.assertj.core.api.Assertions.assertThat;

/** 领域不变量：版本单调 + eventId 幂等（不依赖 broker）。 */
@SpringBootTest(properties = {
        "app.consumer.enabled=false",
        "spring.sql.init.mode=always"
})
class OrderStatusServiceTest {

    @Autowired
    JdbcTemplate jdbc;
    @Autowired
    OrderStatusService service;
    @Autowired
    OrderRepository orders;
    @Autowired
    ProcessedEventRepository processed;
    @Autowired
    AuditRepository audit;

    @BeforeEach
    void seed() {
        jdbc.update("DELETE FROM audit");
        jdbc.update("DELETE FROM processed_events");
        jdbc.update("DELETE FROM orders");
        orders.insert("ORD-S1", "T-A", "PENDING", 1);
    }

    @Test
    void appliesNewerVersion() {
        ApplyResult r = service.applyEvent(new OrderEvent("evt-s-new", "ORD-S1", "PAID", 2));
        assertThat(r).isEqualTo(ApplyResult.APPLIED);
        assertThat(orders.find("ORD-S1").status()).isEqualTo("PAID");
        assertThat(orders.find("ORD-S1").version()).isEqualTo(2);
        assertThat(audit.countApplied("ORD-S1")).isEqualTo(1);
    }

    @Test
    void rejectsOlderVersion() {
        ApplyResult first = service.applyEvent(new OrderEvent("evt-s-v2", "ORD-S1", "PAID", 2));
        assertThat(first).isEqualTo(ApplyResult.APPLIED);
        ApplyResult stale = service.applyEvent(new OrderEvent("evt-s-v1", "ORD-S1", "PENDING", 1));
        assertThat(stale).isEqualTo(ApplyResult.REJECTED_STALE);
        assertThat(orders.find("ORD-S1").status()).isEqualTo("PAID");
        assertThat(audit.countRejected("ORD-S1")).isEqualTo(1);
    }

    @Test
    void duplicateEventIdIsNotAppliedTwice() {
        OrderEvent e = new OrderEvent("evt-s-dup", "ORD-S1", "PAID", 2);
        assertThat(service.applyEvent(e)).isEqualTo(ApplyResult.APPLIED);
        assertThat(service.applyEvent(e)).isEqualTo(ApplyResult.DUPLICATE);
        assertThat(audit.countApplied("ORD-S1")).isEqualTo(1);
        assertThat(processed.countForOrder("ORD-S1")).isEqualTo(1);
    }

    @Test
    void missingOrderIsRejected() {
        ApplyResult r = service.applyEvent(new OrderEvent("evt-s-miss", "ORD-NOPE", "PAID", 2));
        assertThat(r).isEqualTo(ApplyResult.REJECTED_ORDER_MISSING);
        assertThat(audit.countRejected("ORD-NOPE")).isEqualTo(1);
    }
}
