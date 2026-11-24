package com.example.orders;

import com.example.orders.domain.OrderEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.AdminClientConfig;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.test.utils.KafkaTestUtils;

import java.time.Duration;
import java.util.Map;
import java.util.Properties;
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

    /** Committed group offset for one partition, or -1 when no offset is committed yet. */
    static long committedOffset(String brokers, String group, String topic, int partition)
            throws Exception {
        Properties props = new Properties();
        props.put(AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, brokers);
        try (AdminClient admin = AdminClient.create(props)) {
            Map<TopicPartition, OffsetAndMetadata> offsets =
                    admin.listConsumerGroupOffsets(group).partitionsToOffsetAndMetadata()
                            .get(10, TimeUnit.SECONDS);
            OffsetAndMetadata value = offsets.get(new TopicPartition(topic, partition));
            return value == null ? -1 : value.offset();
        }
    }
}
