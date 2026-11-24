package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.example.orders.domain.OrderRecord;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.DeliveryLogRepository;
import com.example.orders.repo.OrderRepository;
import com.example.orders.repo.ProcessedEventRepository;
import com.example.orders.service.ApplyInterceptor;
import org.awaitility.Awaitility;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.kafka.test.context.EmbeddedKafka;

import java.nio.file.Path;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * 重启 / 部分失败 / 恢复：文件型 H2 + 真实嵌入式 broker。
 * 覆盖边界（如实声明）：重启的是 Spring context，不是 JVM 崩溃。
 */
@SpringBootTest(properties = {
        "spring.kafka.bootstrap-servers=${spring.embedded.kafka.brokers}",
        "app.consumer.enabled=false",
        "app.group=restart-harness"
})
@EmbeddedKafka(partitions = 2, topics = {"order.status.events"},
        brokerProperties = {"auto.create.topics.enable=false"})
class RestartRecoveryTest {

    @Value("${spring.embedded.kafka.brokers}")
    String brokers;

    @TempDir
    Path tempDir;

    @Test
    void restartKeepsStateAndAppliesOnce() throws Exception {
        Path db = tempDir.resolve("restart-db");
        String eventId = "evt-restart-1";
        // Same consumer group across both contexts: offsets persist in Kafka, so
        // the restarted instance only sees the newly produced duplicate.
        String group = "restart-" + UUID.randomUUID();

        try (ConfigurableApplicationContext ctx = start(db, null, group)) {
            ctx.getBean(OrderRepository.class).insert("ORD-RS", "T-A", "PENDING", 1);
            TestKafka.send(TestKafka.template(brokers), "order.status.events", 0, "ORD-RS",
                    new OrderEvent(eventId, "ORD-RS", "PAID", 2));
            awaitStatus(ctx, "ORD-RS", "PAID");
        }

        try (ConfigurableApplicationContext ctx = start(db, null, group)) {
            OrderRepository orders = ctx.getBean(OrderRepository.class);
            assertThat(orders.find("ORD-RS").status()).isEqualTo("PAID");

            TestKafka.send(TestKafka.template(brokers), "order.status.events", 0, "ORD-RS",
                    new OrderEvent(eventId, "ORD-RS", "PAID", 2));

            Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                    .untilAsserted(() -> {
                        assertThat(ctx.getBean(DeliveryLogRepository.class).countForOrder("ORD-RS"))
                                .isEqualTo(2);
                        assertThat(ctx.getBean(AuditRepository.class).countApplied("ORD-RS")).isEqualTo(1);
                    });
            assertThat(ctx.getBean(ProcessedEventRepository.class).countForOrder("ORD-RS")).isEqualTo(1);
            assertThat(orders.find("ORD-RS").version()).isEqualTo(2);
        }
    }

    @Test
    void rollbackThenRedeliverExactlyOnce() throws Exception {
        Path db = tempDir.resolve("rollback-db");
        FailOnceInterceptor failing = new FailOnceInterceptor();

        try (ConfigurableApplicationContext ctx = start(db, failing, UUID.randomUUID().toString())) {
            ctx.getBean(OrderRepository.class).insert("ORD-RB", "T-A", "PENDING", 1);
            TestKafka.send(TestKafka.template(brokers), "order.status.events", 0, "ORD-RB",
                    new OrderEvent("evt-rb-1", "ORD-RB", "PAID", 2));

            Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                    .untilAsserted(() -> {
                        assertThat(ctx.getBean(DeliveryLogRepository.class).countForOrder("ORD-RB"))
                                .isEqualTo(2);
                        assertThat(ctx.getBean(OrderRepository.class).find("ORD-RB").status())
                                .isEqualTo("PAID");
                        assertThat(ctx.getBean(AuditRepository.class).countApplied("ORD-RB"))
                                .isEqualTo(1);
                    });
            assertThat(ctx.getBean(ProcessedEventRepository.class).countForOrder("ORD-RB")).isEqualTo(1);
            assertThat(ctx.getBean(AuditRepository.class).countRejected("ORD-RB")).isZero();
            assertThat(failing.attempts()).isGreaterThanOrEqualTo(2);
        }
    }

    private void awaitStatus(ConfigurableApplicationContext ctx, String orderId, String status) {
        Awaitility.await().atMost(TestKafka.timeout()).pollInterval(Duration.ofMillis(200))
                .untilAsserted(() ->
                        assertThat(ctx.getBean(OrderRepository.class).find(orderId).status())
                                .isEqualTo(status));
    }

    private ConfigurableApplicationContext start(Path db, ApplyInterceptor interceptor, String group) {
        Map<String, Object> props = new HashMap<>();
        props.put("spring.datasource.url", "jdbc:h2:file:" + db.toAbsolutePath()
                + ";DB_CLOSE_ON_EXIT=FALSE");
        props.put("spring.sql.init.mode", "always");
        props.put("spring.kafka.bootstrap-servers", brokers);
        props.put("spring.kafka.consumer.group-id", group);
        props.put("spring.kafka.consumer.auto-offset-reset", "earliest");
        props.put("spring.kafka.consumer.enable-auto-commit", "false");
        props.put("spring.kafka.listener.ack-mode", "manual_immediate");
        props.put("app.topic", "order.status.events");
        props.put("app.group", group);
        props.put("app.consumer.enabled", "true");
        props.put("app.interceptor.enabled", interceptor == null ? "true" : "false");

        SpringApplicationBuilder builder = new SpringApplicationBuilder(OrderServiceApplication.class)
                .web(WebApplicationType.NONE);
        if (interceptor != null) {
            builder.initializers(ctx -> ctx.getBeanFactory()
                    .registerSingleton("testApplyInterceptor", interceptor));
        }
        // Command-line args have higher precedence than application.yml, so the
        // per-test file database and consumer group really take effect here.
        String[] args = props.entrySet().stream()
                .map(e -> "--" + e.getKey() + "=" + e.getValue())
                .toArray(String[]::new);
        return builder.run(args);
    }

    /** 第一次写后注入失败，使事务回滚；重投时放行。 */
    static final class FailOnceInterceptor implements ApplyInterceptor {
        private final AtomicBoolean failed = new AtomicBoolean();
        private final AtomicInteger attempts = new AtomicInteger();

        @Override
        public void afterStateWrite(OrderEvent event, OrderRecord before) {
            attempts.incrementAndGet();
            if (failed.compareAndSet(false, true)) {
                throw new IllegalStateException("injected failure after state write");
            }
        }

        int attempts() {
            return attempts.get();
        }
    }
}
