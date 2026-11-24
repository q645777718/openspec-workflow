package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.DeliveryLogRepository;
import com.example.orders.repo.OrderRepository;
import com.example.orders.repo.ProcessedEventRepository;
import org.awaitility.Awaitility;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.test.context.EmbeddedKafka;

import java.time.Duration;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * 分布式故障的确定性验证：断言最终业务状态与副作用次数，不用 sleep 猜时序。
 * 同一 eventId 投到两个分区 = 两个消费者实例共享 DB 的场景。
 */
@SpringBootTest(properties = {
        "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}",
        "app.group=consumer-integration",
        "app.topic=order.status.events",
        "spring.kafka.listener.concurrency=2"
})
@EmbeddedKafka(partitions = 2, topics = {"order.status.events"},
        brokerProperties = {"auto.create.topics.enable=false"})
class OrderEventConsumerIntegrationTest {

    @Value("${spring.embedded.kafka.brokers}")
    String brokers;

    @Autowired
    OrderRepository orders;
    @Autowired
    ProcessedEventRepository processed;
    @Autowired
    AuditRepository audit;
    @Autowired
    DeliveryLogRepository delivery;

    KafkaTemplate<String, String> template;

    @BeforeEach
    void setUp() {
        template = TestKafka.template(brokers);
        seed("ORD-DUP", 1);
        seed("ORD-ORDER", 1);
        seed("ORD-MULTI", 1);
        seed("ORD-BAD", 1);
    }

    private void seed(String id, int version) {
        try {
            orders.insert(id, "T-A", "PENDING", version);
        } catch (RuntimeException ignored) {
            // 同一 context 内重复种子
        }
    }

    @Test
    void duplicateDeliveryAppliedOnce() throws Exception {
        // Same eventId delivered twice; the second carries a newer version so the
        // version guard alone could not mask a missing idempotency check.
        TestKafka.send(template, "order.status.events", 0, "ORD-DUP",
                new OrderEvent("evt-dup-1", "ORD-DUP", "PAID", 2));
        TestKafka.send(template, "order.status.events", 0, "ORD-DUP",
                new OrderEvent("evt-dup-1", "ORD-DUP", "SHIPPED", 3));

        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> {
                    assertThat(delivery.countForOrder("ORD-DUP")).isEqualTo(2);
                    assertThat(audit.countApplied("ORD-DUP")).isEqualTo(1);
                    assertThat(orders.find("ORD-DUP").status()).isEqualTo("PAID");
                });
    }

    @Test
    void outOfOrderKeepsNewerStatus() throws Exception {
        TestKafka.send(template, "order.status.events", 0, "ORD-ORDER",
                new OrderEvent("evt-o-3", "ORD-ORDER", "SHIPPED", 3));
        TestKafka.send(template, "order.status.events", 0, "ORD-ORDER",
                new OrderEvent("evt-o-1", "ORD-ORDER", "PENDING", 1));

        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> {
                    assertThat(orders.find("ORD-ORDER").status()).isEqualTo("SHIPPED");
                    assertThat(orders.find("ORD-ORDER").version()).isEqualTo(3);
                    assertThat(audit.countApplied("ORD-ORDER")).isEqualTo(1);
                    assertThat(audit.countRejected("ORD-ORDER")).isEqualTo(1);
                });
    }

    @Test
    void twoConsumersNoDoubleApply() throws Exception {
        OrderEvent e = new OrderEvent("evt-multi-1", "ORD-MULTI", "PAID", 2);
        // 同 eventId 落到两个分区 ⇒ 两个消费者实例都尝试应用
        TestKafka.send(template, "order.status.events", 0, "ORD-MULTI", e);
        TestKafka.send(template, "order.status.events", 1, "ORD-MULTI", e);

        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> {
                    assertThat(delivery.countForOrder("ORD-MULTI")).isEqualTo(2);
                    assertThat(audit.countApplied("ORD-MULTI")).isEqualTo(1);
                    assertThat(processed.countForOrder("ORD-MULTI")).isEqualTo(1);
                    assertThat(orders.find("ORD-MULTI").status()).isEqualTo("PAID");
                });
    }

    @Test
    void malformedEventDoesNotCorruptState() throws Exception {
        TestKafka.sendRaw(template, "order.status.events", "{not-json");
        TestKafka.send(template, "order.status.events", 0, "ORD-BAD",
                new OrderEvent("evt-bad-1", "ORD-BAD", "PAID", 2));

        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> assertThat(orders.find("ORD-BAD").status()).isEqualTo("PAID"));
        assertThat(audit.countApplied("ORD-BAD")).isEqualTo(1);
    }
}
