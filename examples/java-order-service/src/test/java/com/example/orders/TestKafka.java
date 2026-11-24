package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.test.utils.KafkaTestUtils;

import java.time.Duration;
import java.util.Map;
import java.util.concurrent.TimeUnit;

/** 测试侧真实 Kafka 生产者（不发往 mock）。 */
final class TestKafka {

    private TestKafka() {
    }

    static KafkaTemplate<String, String> template(String brokers) {
        Map<String, Object> props = KafkaTestUtils.producerProps(brokers);
        props.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        props.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        return new KafkaTemplate<>(new DefaultKafkaProducerFactory<>(props));
    }

    static void send(KafkaTemplate<String, String> template, String topic, int partition,
                     String key, OrderEvent event) throws Exception {
        String json = new ObjectMapper().writeValueAsString(event);
        template.send(new ProducerRecord<>(topic, partition, key, json))
                .get(10, TimeUnit.SECONDS);
    }

    static void sendRaw(KafkaTemplate<String, String> template, String topic, String payload)
            throws Exception {
        template.send(topic, "raw", payload).get(10, TimeUnit.SECONDS);
    }

    static Duration timeout() {
        return Duration.ofSeconds(30);
    }
}
