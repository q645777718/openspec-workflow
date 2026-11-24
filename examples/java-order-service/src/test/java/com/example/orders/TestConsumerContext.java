package com.example.orders;

import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;

import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/**
 * Starts an independent Spring consumer context against a shared file DB.
 *
 * Boundary: this is an independent consumer instance/context in the same JVM,
 * not a separate OS process. The JVM-crash boundary is documented in the
 * acceptance report and is not claimed by this harness.
 */
final class TestConsumerContext {

    private TestConsumerContext() {
    }

    static ConfigurableApplicationContext start(Path db, String brokers, String group) {
        Map<String, Object> props = new HashMap<>();
        props.put("spring.datasource.url", "jdbc:h2:file:" + db.toAbsolutePath()
                + ";DB_CLOSE_ON_EXIT=FALSE");
        props.put("spring.sql.init.mode", "always");
        props.put("spring.kafka.bootstrap-servers", brokers);
        props.put("spring.kafka.consumer.group-id", group);
        props.put("spring.kafka.consumer.auto-offset-reset", "earliest");
        props.put("spring.kafka.consumer.enable-auto-commit", "false");
        props.put("spring.kafka.listener.ack-mode", "manual_immediate");
        props.put("spring.kafka.listener.concurrency", "1");
        props.put("app.topic", "order.status.events");
        props.put("app.group", group);
        props.put("app.consumer.enabled", "true");
        props.put("logging.level.root", "warn");

        String[] args = props.entrySet().stream()
                .map(e -> "--" + e.getKey() + "=" + e.getValue())
                .toArray(String[]::new);
        return new SpringApplicationBuilder(OrderServiceApplication.class)
                .web(WebApplicationType.NONE)
                .run(args);
    }
}
