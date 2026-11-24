package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.OrderRepository;
import com.example.orders.repo.ProcessedEventRepository;
import org.awaitility.Awaitility;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.test.context.EmbeddedKafka;

import java.nio.file.Path;
import java.time.Duration;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Starts two independent consumer contexts in one group, closes one to trigger a
 * rebalance, then verifies the remaining instance continues from committed
 * offsets and still protects against duplicate side effects.
 *
 * Boundary: two contexts/consumer instances in one JVM; not a multi-host or
 * separate-JVM crash test. Those are reported separately.
 */
@SpringBootTest(properties = {"app.consumer.enabled=false"})
@EmbeddedKafka(partitions = 2, topics = {"order.status.events"},
        brokerProperties = {"auto.create.topics.enable=false"})
class RebalanceContinuationTest {

    private static final String TOPIC = "order.status.events";

    @Value("${spring.embedded.kafka.brokers}")
    String brokers;

    @TempDir
    Path tempDir;

    @Test
    void rebalanceKeepsProcessingAndOffsets() throws Exception {
        Path db = tempDir.resolve("rebalance-db");
        String group = "rebalance-" + UUID.randomUUID();
        ConfigurableApplicationContext first = TestConsumerContext.start(db, brokers, group);
        ConfigurableApplicationContext second = TestConsumerContext.start(db, brokers, group);
        try {
            OrderRepository orders = first.getBean(OrderRepository.class);
            orders.insert("ORD-R0", "T-A", "PENDING", 1);
            orders.insert("ORD-R1", "T-A", "PENDING", 1);
            KafkaTemplate<String, String> template = TestKafka.template(brokers);

            TestKafka.send(template, TOPIC, 0, "ORD-R0",
                    new OrderEvent("evt-r0", "ORD-R0", "PAID", 2));
            TestKafka.send(template, TOPIC, 1, "ORD-R1",
                    new OrderEvent("evt-r1", "ORD-R1", "PAID", 2));
            awaitStatus(first, "ORD-R0", "PAID");
            awaitStatus(first, "ORD-R1", "PAID");
            awaitOffset(group, 0, 1);
            awaitOffset(group, 1, 1);

            // Closing one instance forces a rebalance; the remaining instance must
            // take over both partitions and continue from committed offsets.
            second.close();

            orders.insert("ORD-R2", "T-A", "PENDING", 1);
            orders.insert("ORD-R3", "T-A", "PENDING", 1);
            TestKafka.send(template, TOPIC, 0, "ORD-R2",
                    new OrderEvent("evt-r2", "ORD-R2", "PAID", 2));
            TestKafka.send(template, TOPIC, 1, "ORD-R3",
                    new OrderEvent("evt-r3", "ORD-R3", "PAID", 2));
            // Duplicate of the first event after rebalance: business side effect
            // must remain exactly once.
            TestKafka.send(template, TOPIC, 0, "ORD-R0",
                    new OrderEvent("evt-r0", "ORD-R0", "PAID", 2));

            awaitStatus(first, "ORD-R2", "PAID");
            awaitStatus(first, "ORD-R3", "PAID");
            awaitOffset(group, 0, 3);
            awaitOffset(group, 1, 2);

            assertThat(first.getBean(AuditRepository.class).countApplied("ORD-R0")).isEqualTo(1);
            assertThat(first.getBean(ProcessedEventRepository.class)
                    .countForOrder("ORD-R0")).isEqualTo(1);
            assertThat(first.getBean(AuditRepository.class).countApplied("ORD-R2")).isEqualTo(1);
            assertThat(first.getBean(AuditRepository.class).countApplied("ORD-R3")).isEqualTo(1);
        } finally {
            if (first.isActive()) {
                first.close();
            }
            if (second.isActive()) {
                second.close();
            }
        }
    }

    private void awaitStatus(ConfigurableApplicationContext ctx, String orderId, String status) {
        Awaitility.await().atMost(TestKafka.timeout())
                .pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> assertThat(
                        ctx.getBean(OrderRepository.class).find(orderId).status())
                        .isEqualTo(status));
    }

    private void awaitOffset(String group, int partition, long minimum) {
        Awaitility.await().atMost(TestKafka.timeout())
                .pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> assertThat(
                        TestKafka.committedOffset(brokers, group, TOPIC, partition))
                        .isGreaterThanOrEqualTo(minimum));
    }
}
