package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.DeliveryLogRepository;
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
 * Two independent Spring consumer contexts in the same consumer group, sharing a
 * file H2 database. Boundary: independent consumer instances/contexts, not two
 * separate JVM processes. The JVM-crash boundary is reported separately.
 */
@SpringBootTest(properties = {"app.consumer.enabled=false"})
@EmbeddedKafka(partitions = 2, topics = {"order.status.events"},
        brokerProperties = {"auto.create.topics.enable=false"})
class MultiConsumerInstanceTest {

    @Value("${spring.embedded.kafka.brokers}")
    String brokers;

    @TempDir
    Path tempDir;

    @Test
    void twoIndependentConsumerInstancesApplyOnce() throws Exception {
        Path db = tempDir.resolve("multi-consumer-db");
        String group = "multi-" + UUID.randomUUID();

        try (ConfigurableApplicationContext first =
                     TestConsumerContext.start(db, brokers, group);
             ConfigurableApplicationContext second =
                     TestConsumerContext.start(db, brokers, group)) {
            first.getBean(OrderRepository.class).insert("ORD-MC", "T-A", "PENDING", 1);
            KafkaTemplate<String, String> template = TestKafka.template(brokers);
            OrderEvent event = new OrderEvent("evt-mc-1", "ORD-MC", "PAID", 2);

            // Same event id on both partitions: both instances may receive it,
            // but the business side effect must happen once.
            TestKafka.send(template, "order.status.events", 0, "ORD-MC", event);
            TestKafka.send(template, "order.status.events", 1, "ORD-MC", event);

            Awaitility.await().atMost(TestKafka.timeout())
                    .pollInterval(Duration.ofMillis(200))
                    .untilAsserted(() -> {
                        assertThat(first.getBean(DeliveryLogRepository.class)
                                .countForOrder("ORD-MC")).isEqualTo(2);
                        assertThat(first.getBean(AuditRepository.class)
                                .countApplied("ORD-MC")).isEqualTo(1);
                        assertThat(first.getBean(ProcessedEventRepository.class)
                                .countForOrder("ORD-MC")).isEqualTo(1);
                        assertThat(first.getBean(OrderRepository.class)
                                .find("ORD-MC").status()).isEqualTo("PAID");
                        assertThat(first.getBean(OrderRepository.class)
                                .find("ORD-MC").version()).isEqualTo(2);
                    });
        }
    }
}
