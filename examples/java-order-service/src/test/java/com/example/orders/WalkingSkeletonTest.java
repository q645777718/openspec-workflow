package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.OrderRepository;
import org.awaitility.Awaitility;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.test.context.EmbeddedKafka;

import java.time.Duration;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * W0：最薄端到端路径（生产 → 嵌入式 broker → 消费 → 落库 → 查询）。
 */
@SpringBootTest(properties = {
        "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}",
        "app.group=walking-skeleton",
        "app.topic=order.status.events"
})
@EmbeddedKafka(partitions = 2, topics = {"order.status.events"},
        brokerProperties = {"auto.create.topics.enable=false"})
class WalkingSkeletonTest {

    @Value("${spring.embedded.kafka.brokers}")
    String brokers;

    @Autowired
    OrderRepository orders;

    @Test
    void eventReachesDatabase() throws Exception {
        orders.insert("ORD-W0", "T-A", "PENDING", 1);
        KafkaTemplate<String, String> template = TestKafka.template(brokers);

        TestKafka.send(template, "order.status.events", 0, "ORD-W0",
                new OrderEvent("evt-w0-1", "ORD-W0", "PAID", 2));

        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() -> assertThat(orders.find("ORD-W0").status()).isEqualTo("PAID"));
    }
}
